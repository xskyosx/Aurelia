"""Local project registry and tamper-evident provenance ledger for NEXUS P0.

This module manages metadata only. It does not execute project code, resolve
dependencies, access devices, or claim that a project has been validated.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping


PROJECT_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{1,62}$")
MATURITY_STATES = {
    "proposed", "research", "simulation", "prototype",
    "validated", "archived",
}
GENESIS_HASH = "0" * 64


class ManifestError(ValueError):
    """Raised when a project manifest is incomplete or unsafe."""


@dataclass(frozen=True)
class ProjectManifest:
    schema_version: int
    project_id: str
    name: str
    description: str
    source_repositories: tuple[str, ...]
    dependencies: tuple[str, ...]
    maturity: str

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> "ProjectManifest":
        if not isinstance(value, Mapping):
            raise ManifestError("manifest must be a JSON object")
        required = {
            "schema_version", "project_id", "name", "description",
            "source_repositories", "dependencies", "maturity",
        }
        missing = sorted(required.difference(value))
        if missing:
            raise ManifestError("missing required fields: " + ", ".join(missing))

        project_id = value["project_id"]
        if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id):
            raise ManifestError(
                "project_id must be 2-63 lowercase letters, digits, dots, "
                "underscores, or hyphens, beginning with a letter or digit"
            )
        if value["schema_version"] != 1:
            raise ManifestError("unsupported manifest schema_version")
        for field_name in ("name", "description"):
            if not isinstance(value[field_name], str) or not value[field_name].strip():
                raise ManifestError(field_name + " must be a non-empty string")

        def string_tuple(field_name: str) -> tuple[str, ...]:
            raw = value[field_name]
            if not isinstance(raw, list) or any(
                not isinstance(item, str) or not item.strip() for item in raw
            ):
                raise ManifestError(field_name + " must be an array of non-empty strings")
            return tuple(raw)

        maturity = value["maturity"]
        if maturity not in MATURITY_STATES:
            raise ManifestError("maturity must be one of: " + ", ".join(sorted(MATURITY_STATES)))

        return cls(
            schema_version=1,
            project_id=project_id,
            name=value["name"].strip(),
            description=value["description"].strip(),
            source_repositories=string_tuple("source_repositories"),
            dependencies=string_tuple("dependencies"),
            maturity=maturity,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "project_id": self.project_id,
            "name": self.name,
            "description": self.description,
            "source_repositories": list(self.source_repositories),
            "dependencies": list(self.dependencies),
            "maturity": self.maturity,
        }


class ProjectFabric:
    """Filesystem-backed project metadata store with a verifiable hash chain."""

    def __init__(self, workspace: str | os.PathLike[str]) -> None:
        self.workspace = Path(workspace).expanduser().resolve()
        self.projects_dir = self.workspace / "projects"
        self.ledger_path = self.workspace / "provenance.jsonl"
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    def register(self, manifest_data: Mapping[str, Any]) -> ProjectManifest:
        manifest = ProjectManifest.from_mapping(manifest_data)
        project_dir = self.projects_dir / manifest.project_id
        manifest_path = project_dir / "project.json"
        if manifest_path.exists():
            raise FileExistsError("project already registered: " + manifest.project_id)

        project_dir.mkdir(parents=False, exist_ok=False)
        try:
            self._atomic_write(manifest_path, manifest.to_dict())
            self.record_event(
                "project.registered",
                manifest.project_id,
                {"name": manifest.name, "maturity": manifest.maturity},
            )
        except Exception:
            # Do not leave a half-registered project directory behind.
            if manifest_path.exists():
                manifest_path.unlink()
            try:
                project_dir.rmdir()
            except OSError:
                pass
            raise
        return manifest

    def get(self, project_id: str) -> ProjectManifest:
        self._validate_project_id(project_id)
        path = self.projects_dir / project_id / "project.json"
        if not path.is_file():
            raise KeyError("unknown project: " + project_id)
        data = json.loads(path.read_text(encoding="utf-8"))
        return ProjectManifest.from_mapping(data)

    def list_projects(self) -> list[ProjectManifest]:
        manifests = []
        for path in sorted(self.projects_dir.glob("*/project.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            manifests.append(ProjectManifest.from_mapping(data))
        return manifests

    def record_event(
        self,
        event_type: str,
        project_id: str | None,
        details: Mapping[str, Any],
    ) -> dict[str, Any]:
        if not isinstance(event_type, str) or not event_type.strip():
            raise ValueError("event_type must be a non-empty string")
        if project_id is not None:
            self._validate_project_id(project_id)
        if not isinstance(details, Mapping):
            raise ValueError("details must be an object")

        previous_hash = self._last_event_hash()
        event = {
            "schema_version": 1,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type.strip(),
            "project_id": project_id,
            "details": dict(details),
            "previous_hash": previous_hash,
        }
        canonical = json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        event["event_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        with self.ledger_path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        return event

    def verify_ledger(self) -> tuple[bool, int]:
        previous_hash = GENESIS_HASH
        count = 0
        if not self.ledger_path.exists():
            return True, 0
        with self.ledger_path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, start=1):
                if not line.strip():
                    continue
                try:
                    event = json.loads(line)
                    supplied_hash = event.pop("event_hash")
                    if event.get("previous_hash") != previous_hash:
                        return False, count
                    canonical = json.dumps(
                        event, sort_keys=True, separators=(",", ":"), ensure_ascii=False
                    )
                    expected_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
                    if supplied_hash != expected_hash:
                        return False, count
                except (json.JSONDecodeError, KeyError, TypeError):
                    return False, count
                previous_hash = supplied_hash
                count += 1
        return True, count

    def _last_event_hash(self) -> str:
        if not self.ledger_path.exists():
            return GENESIS_HASH
        last_hash = GENESIS_HASH
        with self.ledger_path.open(encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    event = json.loads(line)
                    last_hash = event["event_hash"]
        return last_hash

    @staticmethod
    def _validate_project_id(project_id: str) -> None:
        if not isinstance(project_id, str) or not PROJECT_ID.fullmatch(project_id):
            raise ManifestError("invalid project_id")

    @staticmethod
    def _atomic_write(path: Path, value: Mapping[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary_name = tempfile.mkstemp(
            prefix=".project-", suffix=".tmp", dir=str(path.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(value, stream, indent=2, sort_keys=True, ensure_ascii=False)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary_name, path)
        except Exception:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
            raise
