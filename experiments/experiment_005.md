# Experiment 005 — Reproducible Run Ledger

**Status:** Software integrity utility  
**Module:** K2 experiment recordkeeping

## Objective

Preserve experiment outputs in an append-only JSON Lines file. Each record includes
its experiment label, seed, status, result payload, timestamp, and the hash of the
previous record. A SHA-256 digest covers each record's canonical JSON content.

## Guarantees and limits

The hash chain detects accidental edits, omissions, reordering, and broken links
when the ledger is verified from its beginning. It is not a digital signature,
does not prove who created a record, and cannot prevent a user with file access
from rewriting the entire ledger and recomputing every hash. Back up important
ledgers independently.

The ledger records simulation output; it does not upgrade a simulation into
physical evidence.

## Python use

```python
from k2_lab.run_ledger import append_record, verify_ledger, read_ledger
from k2_lab.multichannel import run_multichannel

result = run_multichannel(seed=13)
append_record("data/k2_runs.jsonl", "003", 13, result,
              notes="Baseline multi-channel run")
print(verify_ledger(read_ledger("data/k2_runs.jsonl")))
```

Verify an existing ledger from the command line:

```bash
python -m k2_lab.run_ledger data/k2_runs.jsonl --verify
```

The JSONL file is local output and is not committed automatically. Keep raw
records and backups under the operator's control.
