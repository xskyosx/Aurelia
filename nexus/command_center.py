"""NEXUS Command Center: read-only desktop views over governed services.

The first release is an inventory and observability surface. It never executes
project code, sends device commands, or changes a device's operating mode.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nexus.project_fabric import ProjectFabric
from nexus.device_api import AdapterRegistry


@dataclass(frozen=True)
class ServiceCard:
    service_id: str
    name: str
    responsibility: str
    state: str


class CommandCenter:
    """Compose safe, read-only snapshots from existing NEXUS services."""

    def __init__(
        self,
        workspace: str | Path | None = None,
        repository_root: str | Path | None = None,
        adapters: AdapterRegistry | None = None,
    ) -> None:
        self.workspace = Path(workspace or Path.home() / ".aurelia" / "nexus")
        self.repository_root = Path(repository_root or Path(__file__).resolve().parents[1])
        self.fabric = ProjectFabric(self.workspace)
        self.adapters = adapters or AdapterRegistry()

    def projects(self) -> list[dict[str, Any]]:
        return [manifest.to_dict() for manifest in self.fabric.list_projects()]

    def devices(self) -> list[dict[str, Any]]:
        """Return descriptors only; never probe or communicate with hardware."""
        result = []
        for descriptor in self.adapters.inventory():
            result.append({
                "device_id": descriptor.device_id,
                "adapter_id": descriptor.adapter_id,
                "make": descriptor.make,
                "model": descriptor.model,
                "firmware": descriptor.firmware,
                "protocol": descriptor.protocol,
                "capabilities": [item.value for item in descriptor.capabilities],
                "safety_class": descriptor.safety_class,
                "mode": self.adapters.get(descriptor.device_id).mode.value,
            })
        return result

    def provenance(self) -> dict[str, Any]:
        valid, entries = self.fabric.verify_ledger()
        return {
            "valid": valid,
            "entries": entries,
            "path": str(self.fabric.ledger_path),
        }

    def blueprints(self) -> list[dict[str, str]]:
        """Index existing NEXUS design references; do not claim CAD validation."""
        docs = self.repository_root / "docs" / "nexus"
        candidates = (
            ("hardware_blueprints.md", "Conceptual hardware reference designs"),
            ("prototype_plan.md", "Staged prototype and verification plan"),
            ("machine_adapter_spec.md", "Device adapter interface specification"),
            ("system_architecture.md", "NEXUS subsystem architecture"),
            ("project_register.md", "Integrated project register"),
        )
        return [
            {"file": filename, "description": description, "path": str(docs / filename),
             "exists": str((docs / filename).is_file()).lower()}
            for filename, description in candidates
        ]

    def services(self) -> list[dict[str, str]]:
        cards = (
            ServiceCard("core", "AURÉLIA Core", "Reasoning and policy boundary", "repository"),
            ServiceCard("fabric", "Project Fabric", "Project metadata and provenance", "active"),
            ServiceCard("devices", "Device Gateway", "Validated adapter inventory", "simulation-only"),
            ServiceCard("blueprints", "Blueprint Studio", "Design reference index", "read-only index"),
            ServiceCard("twins", "Digital Twin Engine", "Simulation and replay", "integration pending"),
            ServiceCard("safety", "Safety Kernel", "Independent authorization and interlocks", "design required"),
            ServiceCard("luna", "LUNA Runtime", "Bounded VM and mission services", "repository"),
            ServiceCard("hippocratia", "Hippocratia", "Contained biological research workflow", "concept stage"),
        )
        return [
            {"service_id": item.service_id, "name": item.name,
             "responsibility": item.responsibility, "state": item.state}
            for item in cards
        ]

    def snapshot(self) -> dict[str, Any]:
        return {
            "projects": self.projects(),
            "devices": self.devices(),
            "provenance": self.provenance(),
            "blueprints": self.blueprints(),
            "services": self.services(),
            "operating_mode": "OBSERVE",
            "physical_io": False,
        }
