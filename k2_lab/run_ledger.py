"""Append-only, hash-chained experiment ledger for the K2 virtual lab."""
import argparse
import hashlib
import json
import os
from datetime import datetime, timezone


GENESIS = "0" * 64


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def entry_hash(entry_without_hash):
    return hashlib.sha256(canonical_json(entry_without_hash).encode("utf-8")).hexdigest()


def read_ledger(path):
    entries = []
    if not os.path.exists(path):
        return entries
    with open(path, "r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError("Invalid JSON at line {}".format(line_number)) from exc
            entries.append(item)
    return entries


def verify_ledger(entries):
    previous = GENESIS
    for index, item in enumerate(entries, 1):
        if not isinstance(item, dict) or "hash" not in item:
            return {"valid": False, "entries_checked": index - 1,
                    "error": "Missing entry hash at index {}".format(index)}
        claimed = item["hash"]
        body = {key: value for key, value in item.items() if key != "hash"}
        if body.get("previous_hash") != previous:
            return {"valid": False, "entries_checked": index - 1,
                    "error": "Broken previous-hash link at index {}".format(index)}
        if entry_hash(body) != claimed:
            return {"valid": False, "entries_checked": index - 1,
                    "error": "Content hash mismatch at index {}".format(index)}
        previous = claimed
    return {"valid": True, "entries_checked": len(entries),
            "head_hash": previous}


def append_record(path, experiment, seed, result, notes=""):
    if not isinstance(result, dict):
        raise ValueError("Experiment result must be a dictionary")
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    existing = read_ledger(path)
    verification = verify_ledger(existing)
    if not verification["valid"]:
        raise ValueError("Refusing to append to invalid ledger: " + verification["error"])
    body = {
        "schema": "ug013-k2-ledger-v1",
        "recorded_utc": datetime.now(timezone.utc).isoformat(),
        "experiment": str(experiment),
        "seed": int(seed),
        "status": str(result.get("status", "UNSPECIFIED")),
        "notes": str(notes),
        "result": result,
        "previous_hash": verification["head_hash"],
    }
    record = dict(body)
    record["hash"] = entry_hash(body)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(canonical_json(record) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", help="JSONL ledger file path")
    parser.add_argument("--verify", action="store_true",
                        help="verify the hash chain without appending")
    args = parser.parse_args()
    entries = read_ledger(args.ledger)
    print(json.dumps(verify_ledger(entries), indent=2))


if __name__ == "__main__":
    main()
