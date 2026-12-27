# AURÉLIA NEXUS — Project Integration Register

This register records the repositories and modules identified during the initial integration survey. It is an inventory, not a claim that code has already been merged.

| Source | Current role / evidence | NEXUS treatment |
|---|---|---|
| [AURÉLIA](https://github.com/xskyosx/Aurelia) | Offline-first assistant, virtual lab, UG-013, LUNA suite, Debian live OS | Core platform and integration host |
| [LUNA OS](https://github.com/xskyosx/luna-os) | MHC-012…016 specs/simulations and archived project artifacts | Preserve as source; import selected modules after audit |
| [chatgpt](https://github.com/xskyosx/chatgpt) | Minimal repository with README/license/security metadata | Review for applicable assets; no assumed runtime role |
| [Auerila](https://github.com/xskyosx/Auerila) | Small duplicate-name repository | Treat as possible typo/archive; do not merge blindly |

## Known AURÉLIA components

- `core/`: role definitions and science labels.
- `luna_suite/`: symbols, bounded assembly, continuity/memory, embodiment simulation, mission control and system monitor.
- `virtual_cpu/`: educational virtual CPU.
- `os/`: Debian live-build foundation.
- `docs/`: architecture, offline AI, memory, device learning and LUNA guidance.
- `tests/`: existing test suite for core, device I/O, LUNA and UG-013 behavior.

## Known LUNA/MHC research families

- MHC-012 octagonal mesh;
- MHC-013 self-reorganizing network;
- MHC-014 mesh and PCB concept;
- MHC-015 direction-control erratum;
- MHC-016 RS-485 bring-up;
- corresponding simulation scripts.

These remain network/compute research models. Their simulated delivery/connectivity metrics are not physical board validation.

## Pending audit before code migration

1. Inspect the periodic-table program and confirm its canonical data source, license, coverage and tests.
2. Inspect all archived project bundles before extracting any source.
3. Map duplicate modules and conflicting names.
4. Record dependency versions, licenses, owners and build instructions.
5. Port one subsystem at a time with tests and provenance.
6. Keep original projects intact until NEXUS integration is independently verified.

## Repository boundaries

NEXUS v0.1 is documented in the AURÉLIA repository on an integration branch. The LUNA repository and other projects have not been modified by this change.
