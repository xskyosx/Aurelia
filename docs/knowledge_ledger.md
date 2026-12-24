# AURÉLIA scientific knowledge ledger

The knowledge ledger is an offline, append-only JSON Lines journal for claims,
experiment notes, and design proposals. It is separate from the conversation
transcript and does not require a model server or API key.

Each entry records:
- a title and claim;
- one explicit status: ESTABLISHED SCIENCE, ACTIVE RESEARCH, HYPOTHESIS,
  SPECULATIVE DESIGN, or SIMULATION;
- the basis for the classification;
- optional source, uncertainty, and superseded-entry ID;
- a unique ID and UTC creation time.

## Use from Python

```python
from ai_core.knowledge import add_entry, read_entries

path = "aurelia_vault/knowledge.jsonl"
entry = add_entry(
    path,
    "K2 phase trial",
    "The synthetic channels show a phase difference under these parameters.",
    "SIMULATION",
    "Computed by the K2 software model; not a physical measurement.",
    uncertainty="Depends on sampling and model assumptions.",
)
print(entry["id"])
for item in read_entries(path):
    print(item["status"], item["title"], item["claim"])
```

Entries are appended, not silently overwritten. To correct or revise a claim,
add a new entry and set `supersedes` to the earlier entry ID. The journal is
plain text and is not encrypted. Store it in Termux's private home directory,
inspect it, and back it up. No automatic source retrieval, model-weight
training, cloud sync, or automatic promotion to established science occurs.

## Tests

Run `python -m unittest discover -s tests` from the repository root.
