"""Opt-in local JSONL journal; never syncs or uploads by itself."""
import json
import os
from datetime import datetime, timezone


def append_memory(path, role, content):
    if role not in ("user", "assistant", "system"):
        raise ValueError("Unsupported memory role")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Memory content must be non-empty text")
    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "role": role,
        "content": content,
    }
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return record


def read_memory(path):
    """Read the local journal. A not-yet-created journal is an empty memory."""
    if not os.path.exists(path):
        return []
    records = []
    with open(path, "r", encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError("Invalid memory JSON on line %d" % number) from exc
            if not isinstance(record, dict) or record.get("role") not in (
                    "user", "assistant", "system") or not isinstance(
                    record.get("content"), str):
                raise ValueError("Invalid memory record on line %d" % number)
            records.append(record)
    return records
