# AURÉLIA NEXUS — Prototype and Verification Plan

## Prototype ladder

### P0 — Software integration sandbox
Deliverables:
- unified project manifest and provenance ledger;
- NEXUS workspace navigation concept;
- AURÉLIA/LUNA/UG-013 service boundaries;
- simulated device registry and conformance tests;
- periodic-table/materials service interface specification.

Acceptance:
- no physical I/O path exists in the reference adapter;
- all synthetic data is visibly labeled;
- deterministic tests pass;
- project links and source provenance are preserved.

### P1 — Digital laboratory
Deliverables:
- digital twins for Hippocratia's isolated chambers;
- acoustic manipulation and microgripper models;
- particle transport, combined-function magnetic optics and resonance models;
- separate materials and biological model pipelines;
- shared experiment ledger.

Acceptance:
- every model states assumptions, units, parameter ranges and validation status;
- seeded runs replay;
- biological and high-energy process models remain isolated.

### P2 — Read-only instrument gateway
Deliverables:
- inventory and telemetry adapters for one selected low-risk instrument family;
- device dashboard and health reporting;
- isolated network and signed adapter packages.

Acceptance:
- no write capability;
- disconnect, stale-data and malformed-message tests pass;
- telemetry provenance and units are complete.

### P3 — Benchtop engineering demonstrator
Deliverables:
- selected low-risk acoustic or optical instrument;
- guarded test fixture and calibrated inert targets;
- independent hardware safety path;
- validated adapter for one exact device model.

Acceptance:
- independent safety review;
- interlock and emergency-stop fault injection;
- operator training and documented SOP;
- no autonomous operation beyond explicitly approved test envelope.

### P4 — Isolated biological research demonstrator
Deliverables:
- contained cell-model/microfluidic workflow;
- imaging and environmental monitoring;
- biosafety review and sample traceability.

Acceptance:
- approved biological protocol and containment;
- validated cleaning/decontamination process;
- separate from accelerator and hazardous-energy hardware.

### P5 — Specialized research systems
Particle accelerator, high-energy beamline, UV-C enclosure, robotics, and patient-facing medical workflows each require their own facility-specific engineering, regulatory review, certified safety controls and specialist operators. They are not unlocked by the generic NEXUS gateway.

## Verification matrix

| Area | Test evidence | Release gate |
|---|---|---|
| Project Fabric | manifest schema, dependency and provenance tests | all projects traceable |
| UG-013/MHC | topology, packet-loss, partition and replay tests | simulation labeled correctly |
| LUNA | VM bounds, memory consent, audit and reset tests | no host escape |
| Science services | units, mass balance, source and uncertainty tests | assumptions visible |
| Device Gateway | identity, schema, timeout, privilege and signature tests | read-only first |
| Safety Kernel | independent fault injection and review | fail-closed behavior |
| Blueprint Studio | revision, BOM, drawing and approval audit | controlled release |
| Desktop OS | VM boot, accessibility, offline and recovery tests | live image remains non-destructive |

## Release gates

No prototype is promoted based solely on a successful software build. Required evidence includes test logs, reviewed design revisions, known limitations, operator instructions, hazard review and reproducible build artifacts.
