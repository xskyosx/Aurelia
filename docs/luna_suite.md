# LUNA Systems Suite

LUNA OS programs are being integrated as a modular, offline-first suite inside
AURÉLIA. This milestone adds four independent modules and one Mission Control
health/self-check entry point.

## Modules

- **013 Symbol Lab** (luna_suite.symbols): reversible starter pair table:
  00 -> 0, 01 -> 1, 10 -> 3; 11 is reserved. Odd-length inputs and unknown
  symbols fail explicitly. The historical vector
  01101011011110 -> 0301030330 is preserved as a reference only; it is not
  falsely described as output from the starter table.
- **LUNA Assembly** (luna_suite.assembly): deterministic A-H register VM with
  SET, MOV, ADD, SUB, MUL, K2, CMP, JMP, JZ, JNZ, PRINT, and HALT. It has a
  configurable instruction ceiling and no eval, imports, filesystem, network,
  or device instructions.
- **Project Eternity Memory** (luna_suite.continuity): local JSON event ledger
  with append-only hash-chained create/edit/soft-delete history, integrity
  verification, and rotating backups. It is readable JSON, NOT encrypted.
  Keep the data file in a private directory; review before sharing.
- **Embodiment Bridge** (luna_suite.embodiment): stable adapter boundary with
  simulated sensor/display responses. Hardware connection and actuation remain
  disabled; this milestone does not activate cameras, microphones, motors, or
  other devices.

- **Host System Monitor** (luna_suite.system_monitor): read-only Linux CPU utilization, memory, and kernel-exposed thermal-zone readings. Unsupported or unavailable metrics are reported as unavailable; the module never controls hardware. These host metrics are separate from UG-013 virtual CPU simulation metrics.\n\n## Mission Control

Run:

    python -m luna_suite.mission_control

Run tests:

    python -m unittest discover -s tests

Mission Control reports module readiness, privacy boundaries, and a self-check.
All modules are usable independently and do not require network access or
third-party dependencies.

## Next hardening milestones

1. Add an explicit export/import format and schema migration tests.
2. Add encryption-at-rest with a user-controlled key and recovery plan before
   storing sensitive data.
3. Add a signed module manifest and capability/permission registry.
4. Add CPU and memory profiling to Mission Control, clearly labeling simulated
   metrics separately from host-device telemetry.
5. Add optional, permission-scoped hardware adapters only after a threat model,
   consent flow, and fail-safe behavior are reviewed.

The UG-013 virtual CPU remains its own educational simulator. Its simulated
registers and steps are not the phone's physical CPU utilization or temperature.
