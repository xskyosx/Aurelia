# AURÉLIA NEXUS — Hardware Blueprints and Schematic Set

**Drawing status:** conceptual system reference, not fabrication-ready drawings.  
**Revision:** NEXUS-HW-0.1

Dimensions, ratings, connector pinouts, wire gauges, clearances, thermal loads, enclosure ratings and protective-device selections must be derived from actual selected components and applicable codes before fabrication.

## Sheet index

| Sheet | Title | Purpose |
|---|---|---|
| NXS-E-001 | Compute and network topology | workstation, isolated device VLAN, gateway, MHC test mesh |
| NXS-E-002 | Safety boundary | independent safety controller, watchdog, interlocks, E-stop chain |
| NXS-M-001 | Modular bench enclosure | serviceable chassis and segregated equipment bays |
| NXS-L-001 | Hippocratia lab partition | physically isolated engineering and biological work zones |
| NXS-P-001 | Particle-assembler research boundary | simulation/diagnostic interfaces and isolated high-energy research zone |
| NXS-D-001 | Data and signal topology | sensor, timestamp, DAQ, provenance and archive flow |

## NXS-E-001 — Compute/network block schematic

```mermaid
flowchart LR
  WS[Local workstation / NEXUS Shell]
  CORE[AURÉLIA + LUNA services]
  MESH[UG-013 / MHC simulation nodes]
  GW[Device Gateway]
  VLAN[Isolated equipment network]
  D1[Read-only instruments]
  D2[Validated bench devices]
  LOG[Append-only experiment archive]

  WS <--> CORE
  CORE <--> MESH
  WS <--> GW
  GW <--> VLAN
  VLAN <--> D1
  VLAN <--> D2
  CORE --> LOG
  GW --> LOG
```

Separate management, research-data and equipment networks. Do not bridge an untrusted instrument network directly to the public internet.

## NXS-E-002 — Independent safety boundary

```mermaid
flowchart TB
  OP[Human operator]
  UI[NEXUS UI / AI request]
  AUTH[Authorization service]
  SAFE[Independent safety controller]
  WD[Hardware watchdog]
  INT[Door / cover / coolant / vacuum / thermal interlocks]
  ESTOP[Hardwired emergency stop]
  OUT[Device enable chain]
  LOAD[Machine energy/process subsystem]

  OP --> UI
  UI --> AUTH
  AUTH --> SAFE
  WD --> SAFE
  INT --> SAFE
  ESTOP --> SAFE
  SAFE --> OUT
  OUT --> LOAD
```

The host OS and AI are not in series as the sole safety mechanism. Emergency stop and protective interlocks must remain effective if the host crashes, loses power, or is compromised. A qualified controls engineer must design the actual circuit and safety integrity level.

## NXS-M-001 — Modular research bench layout

Reference layout only; start with a benchtop modular rack and scale after a load, thermal, vibration and access study.

- Bay A — compute/network: workstation, storage, managed switches, isolated gateway.
- Bay B — instrument interface: low-voltage DAQ, isolated signal conditioning, sensor hubs.
- Bay C — engineering test volume: optics, acoustic experiments, inert test articles, guarded motion stages.
- Bay D — biological research enclosure: physically separate, cleanable, risk-assessed cell-model equipment.
- Bay E — safety/service: independent safety controller, power distribution, cooling, service disconnects.

Keep biological fluids and samples physically separate from high-energy, vacuum, particle-beam and UV-C equipment. Use separate utilities and containment appropriate to the assessed hazards.

## NXS-L-001 — Hippocratia dual-zone concept

```mermaid
flowchart LR
  A[Engineering chamber\nacoustic / optics / inert test articles]
  B[Biological chamber\ncell models / microfluidics / imaging]
  S[Service bay\ncompute / DAQ / safety]
  A --- S
  B --- S
  A -.-|no shared sample path| B
```

The two work volumes are physically isolated. Shared compute and data services do not imply shared fluid paths, exhaust paths, samples, or process tooling.

## NXS-P-001 — Particle assembler separation

The particle research system is a simulation-led research program with a strict boundary between:
- accelerator and beam-transport physics models;
- magnetic optics and resonance models;
- non-biological materials-processing models;
- biological materials and patient-derived cell research.

No biological samples enter a high-energy beam path. The particle assembler does not manufacture ordinary matter from elementary particles; ordinary materials require chemistry, deposition, and precision fabrication. Magnetic fields directly manipulate charged particles; neutral matter requires different physical mechanisms.

## Prototype BOM categories

- Compute: workstation, storage, managed network switch, isolated gateway.
- Control: real-time controller for approved bench tasks, independent safety controller, watchdog.
- Measurement: DAQ, calibrated temperature/pressure/flow sensors, optical metrology.
- Enclosure: modular frame, guarded panels, vibration isolation, service access.
- Lab: microscope/imaging, microfluidics and culture instruments selected by validated biological protocol.
- Engineering: acoustic transducer test fixtures, inert calibration targets, low-energy motion stage.
- Safety: protective enclosures, rated disconnects, interlocks, emergency stop, ventilation/cooling as required by hazard analysis.

Do not select voltage/current ratings, radiation shielding, vacuum components, UV-C sources, or accelerator parts until the exact device, environment, hazard analysis and applicable standards are known.

## Drawing release checklist

A drawing becomes fabrication-released only after:
- component datasheets and lifecycle status attached;
- mechanical loads, tolerances and thermal calculations reviewed;
- electrical protection, grounding, isolation and enclosure ratings checked;
- fluid, pressure, ventilation and containment requirements checked;
- hazard analysis and independent safety review signed;
- prototype test plan and acceptance criteria approved;
- revision, author, reviewer and change history recorded.
