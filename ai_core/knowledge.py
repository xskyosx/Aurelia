"""Offline scientific knowledge ledger with explicit evidence labels.

This is an append-only, user-inspectable journal. It does not train model weights,
fetch sources, or promote hypotheses to facts automatically.
"""
import json
import os
import uuid
from datetime import datetime, timezone

STATUSES = (
    "ESTABLISHED SCIENCE",
    "ACTIVE RESEARCH",
    "HYPOTHESIS",
    "SPECULATIVE DESIGN",
    "SIMULATION",
)
REQUIRED_TEXT = ("title", "claim", "basis")


def add_entry(path, title, claim, status, basis, *, source=None,
              uncertainty=None, supersedes=None):
    values = {"title": title, "claim": claim, "basis": basis}
    for field, value in values.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError("%s must be non-empty text" % field)
    if status not in STATUSES:
        raise ValueError("Unknown scientific status: %s" % status)
    if source is not None and not isinstance(source, str):
        raise ValueError("source must be text or None")
    if uncertainty is not None and not isinstance(uncertainty, str):
        raise ValueError("uncertainty must be text or None")
    if supersedes is not None and not isinstance(supersedes, str):
        raise ValueError("supersedes must be an entry ID or None")

    entry = {
        "id": uuid.uuid4().hex,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "title": title.strip(),
        "claim": claim.strip(),
        "status": status,
        "basis": basis.strip(),
        "source": source.strip() if source else None,
        "uncertainty": uncertainty.strip() if uncertainty else None,
        "supersedes": supersedes,
    }
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
    return entry


def read_entries(path):
    """Return validated ledger entries; missing ledger means an empty ledger."""
    if not os.path.exists(path):
        return []
    entries = []
    seen = set()
    with open(path, "r", encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError("Invalid ledger JSON on line %d" % number) from exc
            if (not isinstance(item, dict) or item.get("status") not in STATUSES
                    or any(not isinstance(item.get(key), str) or not item[key].strip()
                           for key in ("id", "title", "claim", "basis"))
                    or item["id"] in seen):
                raise ValueError("Invalid or duplicate ledger entry on line %d" % number)
            seen.add(item["id"])
            entries.append(item)
    return entries
