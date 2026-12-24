"""Local, append-only LUNA continuity ledger with tamper-evident history.

The JSON file is readable and is NOT encrypted. Keep it in a private directory.
"""
import hashlib
import json
import os
import shutil
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

GENESIS = "GENESIS"


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _hash(value):
    return hashlib.sha256(_canonical(value)).hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class ContinuityLedger:
    def __init__(self, path, backups_to_keep=3):
        self.path = Path(path).expanduser()
        self.backup_dir = self.path.parent / "backups"
        self.backups_to_keep = max(1, int(backups_to_keep))

    def _load(self):
        if not self.path.exists():
            return {"format_version": 1, "events": []}
        with self.path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if data.get("format_version") != 1 or not isinstance(data.get("events"), list):
            raise ValueError("Unsupported or invalid continuity ledger.")
        return data

    @staticmethod
    def verify(data):
        previous = GENESIS
        for index, event in enumerate(data.get("events", []), 1):
            supplied = event.get("event_hash")
            body = {key: value for key, value in event.items() if key != "event_hash"}
            if event.get("previous_hash") != previous:
                return {"valid": False, "events_checked": index - 1, "error": "Broken hash link at event %d" % index}
            if _hash(body) != supplied:
                return {"valid": False, "events_checked": index - 1, "error": "Content hash mismatch at event %d" % index}
            previous = supplied
        return {"valid": True, "events_checked": len(data.get("events", [])), "head_hash": previous}

    def _save(self, data):
        verification = self.verify(data)
        if not verification["valid"]:
            raise ValueError("Refusing to save invalid ledger: " + verification["error"])
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix=self.path.name + ".", dir=str(self.path.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(data, handle, ensure_ascii=False, indent=2)
                handle.write("\\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, self.path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)

    def _append(self, data, memory_id, action, payload):
        previous = data["events"][-1]["event_hash"] if data["events"] else GENESIS
        event = {"event_id": str(uuid.uuid4()), "memory_id": memory_id,
                 "action": action, "timestamp": _now(), "payload": payload,
                 "previous_hash": previous}
        event["event_hash"] = _hash(event)
        data["events"].append(event)
        self._save(data)
        return event

    def add(self, title, text, tags=None, visibility="private"):
        if not isinstance(title, str) or not title.strip() or not isinstance(text, str) or not text.strip():
            raise ValueError("title and text must be non-empty strings")
        if visibility not in {"private", "public"}:
            raise ValueError("visibility must be private or public")
        data, memory_id = self._load(), str(uuid.uuid4())
        self._append(data, memory_id, "create", {"title": title.strip(), "text": text.strip(),
                      "tags": list(tags or []), "visibility": visibility})
        return memory_id

    def list(self, include_deleted=False):
        data, records = self._load(), {}
        verified = self.verify(data)
        if not verified["valid"]:
            raise ValueError("Continuity integrity check failed: " + verified["error"])
        for event in data["events"]:
            mid, action = event["memory_id"], event["action"]
            if action == "create":
                records[mid] = {"id": mid, "created": event["timestamp"], "updated": event["timestamp"],
                                "deleted": False, **event["payload"]}
            elif action == "update" and mid in records:
                records[mid].update(event["payload"])
                records[mid]["updated"] = event["timestamp"]
            elif action == "delete" and mid in records:
                records[mid]["deleted"] = True
                records[mid]["updated"] = event["timestamp"]
        return [item for item in records.values() if include_deleted or not item["deleted"]]

    def edit(self, memory_id, **changes):
        allowed = {"title", "text", "tags", "visibility"}
        if not changes or set(changes) - allowed:
            raise ValueError("Provide supported fields: title, text, tags, visibility")
        existing = next((item for item in self.list() if item["id"] == memory_id), None)
        if existing is None:
            raise ValueError("Active memory not found")
        if "visibility" in changes and changes["visibility"] not in {"private", "public"}:
            raise ValueError("visibility must be private or public")
        self._append(self._load(), memory_id, "update", changes)
        return memory_id

    def delete(self, memory_id):
        existing = next((item for item in self.list() if item["id"] == memory_id), None)
        if existing is None:
            raise ValueError("Active memory not found")
        self._append(self._load(), memory_id, "delete", {"reason": "user-requested"})
        return memory_id

    def backup(self):
        if not self.path.exists():
            raise FileNotFoundError("No continuity ledger exists yet")
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        target = self.backup_dir / ("continuity-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
        shutil.copy2(self.path, target)
        backups = sorted(self.backup_dir.glob("continuity-*.json"), reverse=True)
        for old in backups[self.backups_to_keep:]:
            old.unlink()
        return target

    def verify_file(self):
        return self.verify(self._load())
