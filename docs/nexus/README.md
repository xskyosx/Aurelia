# AURÉLIA NEXUS — Unified Research and Machine Operations Platform

**Program:** AURÉLIA NEXUS  
**Architecture baseline:** 0.1  
**Parent platform:** AURÉLIA / UG-013  
**Status:** design + simulation prototype; not a production machine controller

AURÉLIA NEXUS unifies the AURÉLIA offline-first assistant, UG-013 virtual CPU and MHC network research, LUNA Systems Suite, periodic-table/materials research, Hippocratia laboratory concepts, and particle-assembler simulations behind one governed platform.

## Product promise

One coherent workspace for:
- local AI assistance and evidence-labeled knowledge;
- project, experiment, model, and artifact management;
- simulation and digital-twin orchestration;
- device discovery through explicit, versioned adapters;
- engineering schematics, mechanical/electrical layouts, BOMs, and prototype records;
- auditable, permissioned operation of supported equipment.

“Universal” means a common capability model and adapter contract—not a claim that every machine is natively supported. Unknown, unverified, or safety-critical devices remain disconnected, read-only, or simulation-only.

## Existing foundations retained

| Existing project | NEXUS role |
|---|---|
| AURÉLIA AI core | assistant, policy-aware reasoning, offline fallback |
| UG-013 virtual CPU | educational compute model and deterministic test harness |
| MHC-012…016 | network topology, routing, bus and device-gateway research |
| LUNA Systems Suite | symbol tools, bounded VM, memory ledger, mission control |
| Periodic-table/materials work | element/isotope/chemistry knowledge services (data source still to be audited) |
| Hippocratia | isolated biomedical research workspace and simulation interface |
| Particle assembler | separate particle, magnetic-optics, resonance and materials-process models |
| AURÉLIA OS | Debian live desktop delivery target |

## System modes

1. **Observe** — read-only inventory, telemetry, and logs.
2. **Simulate** — digital twins and synthetic experiments; no physical output.
3. **Bench** — approved low-risk equipment behind a validated adapter and independent hardware interlocks.
4. **Restricted lab** — specialized authorization, validated SOPs, independent safety review, and physical safeguards.
5. **Emergency stop** — independent hardware stop path; software AI cannot override it.

Default mode is Simulate. A mode change is explicit, logged, and scoped to named equipment.

## Core architecture

- **NEXUS Shell:** unified project, device, lab, and blueprint workspace.
- **AURÉLIA Core:** assistant, local models, policy and evidence ledger.
- **Project Fabric:** versioned project manifests, dependencies, artifacts, and provenance.
- **UG-013 Fabric:** virtual CPU and distributed MHC mesh simulations.
- **LUNA Runtime:** bounded symbols/assembly VM, memory ledger, mission control.
- **Science Services:** periodic table, chemistry, materials, particle and biological models.
- **Digital Twin Engine:** deterministic simulation interfaces and replayable experiments.
- **Device Gateway:** adapter registry, discovery, telemetry, capability negotiation.
- **Safety Kernel:** independent authorization, limits, interlocks, watchdog and emergency stop.
- **Blueprint Studio:** versioned schematics, CAD references, wiring diagrams, BOMs, build and verification records.

## Trust and safety invariants

- AI suggestions are not machine commands.
- No unrestricted shell, root, PLC, robot, medical-device, accelerator, or laboratory control is granted to an AI process.
- A device must declare identity, firmware, interface, capabilities, units, limits, calibration state, and safety class.
- An adapter must pass conformance tests and be reviewed before it can expose any physical operation.
- High-energy particle systems, UV-C, biological material handling, robotics, and patient-facing equipment require domain-specific independent safety systems.
- Hippocratia's biological workflow remains physically and logically isolated from accelerator/particle-beam workflows.
- Simulation output is labeled synthetic and cannot be represented as physical measurement.
- Every experiment records inputs, versions, random seed, operator/authorization, environment, outputs, and validation status.

## Delivery strategy

NEXUS is an integration layer and migration plan. Existing projects remain intact while adapters and manifests are added. No original repository or project is deleted or silently rewritten. Cross-repository imports occur only after license, provenance, dependency, and test review.

See:
- [System architecture](system_architecture.md)
- [Machine adapter specification](machine_adapter_spec.md)
- [Hardware blueprints and schematics](hardware_blueprints.md)
- [Prototype and verification plan](prototype_plan.md)
- [Project integration register](project_register.md)
