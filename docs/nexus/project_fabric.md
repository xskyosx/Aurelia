# Project Fabric — P0 quick start

Project Fabric is the local metadata registry for AURÉLIA NEXUS. It records
project identity, source repositories, declared dependencies, maturity state,
and an append-only, hash-chained provenance event stream.

## Example

```python
from nexus.project_fabric import ProjectFabric

fabric = ProjectFabric("./nexus-workspace")
fabric.register({
    "schema_version": 1,
    "project_id": "ug013",
    "name": "UG-013",
    "description": "Educational virtual compute and mesh simulations.",
    "source_repositories": ["https://github.com/xskyosx/luna-os"],
    "dependencies": [],
    "maturity": "simulation",
})
print(fabric.list_projects())
print(fabric.verify_ledger())
```

## Trust boundaries

- This service stores metadata; it does not execute project code or install dependencies.
- Project IDs are constrained to safe path components.
- Duplicate registrations fail rather than silently overwrite existing records.
- Provenance events form a SHA-256 hash chain. This makes accidental or
  unsophisticated edits detectable, but is **not** a cryptographic signature,
  remote backup, or immutable/WORM storage guarantee.
- Maturity is descriptive metadata, not proof of scientific or hardware validation.
- No device I/O is performed.
