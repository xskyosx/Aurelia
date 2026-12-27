# AURÉLIA NEXUS — System Architecture

## 1. Logical topology

```mermaid
flowchart TB
  UI[NEXUS Shell / Workspace]
  AI[AURÉLIA Core]
  PF[Project Fabric + Provenance]
  SCI[Science Services]
  DT[Digital Twin Engine]
  UG[UG-013 / MHC Fabric]
  LUNA[LUNA Runtime]
  BG[Device Gateway]
  SK[Independent Safety Kernel]
  HW[Verified Device Adapters]
  DEV[Supported Machines / Instruments]

  UI <--> AI
  UI <--> PF
  AI <--> SCI
  PF <--> DT
  DT <--> UG
  AI <--> LUNA
  UI <--> BG
  BG --> SK
  SK --> HW
  BG <--> HW
  HW <--> DEV
  DT -. simulation only .-> BG
```

The dashed simulation relationship is a one-way model interface by default. A digital twin cannot energize a physical device.

## 2. Runtime planes

### Experience plane
Desktop shell, project browser, lab notebook, device dashboard, schematic viewer, and role-aware approvals.

### Intelligence plane
AURÉLIA assistant and specialized agents. Agents may research, draft plans, inspect telemetry, run approved simulations, and propose adapter actions. They do not own the safety boundary.

### Scientific plane
Independent, versioned services for:
- periodic-table elements, isotopes, electron configurations and provenance;
- stoichiometry, reaction constraints, material composition and uncertainty;
- particle species, charge states, beam transport and diagnostics;
- magnetic optics and resonance models;
- deposition, implantation and materials-process models;
- cell/scaffold and biocompatibility models, isolated from high-energy workflows.

Each service labels values as measured, sourced, assumed, simulated, or inferred.

### Compute plane
UG-013 virtual CPU and MHC-012…016 network models remain educational/simulation components. MHC mesh nodes can distribute independent jobs after deterministic replay and fault-tolerance tests. They are not assumed to be physical processors or certified industrial networks.

### Device plane
A gateway normalizes discovery, telemetry, command schemas, health, calibration and capability declarations. It does not erase device-specific semantics.

### Safety plane
A separate controller enforces hardware limits, interlocks, watchdogs, safe states, emergency stop and authorization. It must be independently testable and must fail closed.

## 3. Device lifecycle

```mermaid
stateDiagram-v2
  [*] --> Discovered
  Discovered --> Quarantined
  Quarantined --> ReadOnly: identity and protocol parsed
  ReadOnly --> Simulated: model available
  Simulated --> Validated: conformance + hazard review passed
  Validated --> Authorized: named operator approval
  Authorized --> BenchEnabled: interlocks healthy
  BenchEnabled --> ReadOnly: revoke / fault / timeout
  Validated --> Quarantined: firmware or config changed
  BenchEnabled --> EmergencyStopped: safety trip
  EmergencyStopped --> Quarantined: manual inspection + reset
```

A firmware, wiring, calibration, or configuration change invalidates the prior validation status.

## 4. Data and provenance

Canonical records:
- ProjectManifest: project ID, owners, source repositories, licenses, dependencies, maturity.
- DeviceManifest: make/model/serial alias, firmware, interface, units, capabilities, limits, safety class.
- ExperimentRecord: hypothesis, protocol, operator, model/adapter versions, seed, environment, raw data, derived data, uncertainty, review.
- BlueprintRecord: revision, CAD/schematic sources, dimensions, tolerances, BOM, hazard review, build state, verification evidence.
- ApprovalRecord: actor, scope, operation class, expiration, rationale, result.

Use UTC timestamps, stable IDs, schema versions, content hashes, and immutable raw-data retention. Suggested formats: JSON/JSONL for manifests and events; HDF5/OME-TIFF for scientific arrays/images; CSV for tabular exports; STEP for mechanical exchange; KiCad project files for electrical schematics where appropriate.

## 5. Security model

- Least privilege; no shared administrator credentials.
- Signed adapter packages and pinned dependencies.
- Device network segmentation; no arbitrary inbound network access.
- Secrets held outside project source.
- Audit log append-only from the application perspective.
- User consent for camera, microphone, file, and memory access.
- Separate roles: viewer, researcher, designer, operator, safety reviewer, administrator.
- Safety reviewer approval cannot be self-issued by the AI agent requesting the action.

## 6. Reliability objectives

- Offline-first operation for core workspace and local project records.
- Deterministic simulation replay where the model supports it.
- Graceful degradation when models, network links, or device adapters fail.
- No silent fallback from a physical adapter to a simulation or vice versa.
- Clear state labels: disconnected, read-only, simulation, validated, authorized, faulted, emergency-stopped.

## 7. Non-goals for v0.1

No universal plug-and-play claim; no autonomous patient treatment; no direct AI control of high-energy accelerators, UV-C sources, industrial robots, vehicles, or safety-critical machinery; no automated OS installation or disk repartitioning; no assumption that a software simulation validates a physical prototype.
