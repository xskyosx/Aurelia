# AURÉLIA NEXUS — Machine Adapter Specification

**Version:** 0.1  
**Default implementation:** simulation-only

## 1. Goal

Provide one stable software contract for heterogeneous equipment while preserving each device's protocol, units, operating envelope, and safety requirements. Adapters are explicit drivers, not magic universal translators.

## 2. Required adapter metadata

Every adapter package declares:
- unique adapter ID and semantic version;
- supported device make/model/revision and firmware range;
- transport (for example USB, serial, Ethernet, Modbus TCP, OPC UA, CAN, vendor SDK);
- protocol and schema version;
- read/write capabilities and engineering units;
- normal operating envelope and fault conditions;
- calibration requirements and expiry;
- safety classification and independent interlock requirements;
- provenance, signature, dependency lock, test evidence, maintainer.

Unknown devices are quarantined. A generic network connection is not evidence of safe controllability.

## 3. Capability classes

| Class | Meaning | v0.1 policy |
|---|---|---|
| inventory | identify device and firmware | allowed |
| telemetry | read status and measurements | read-only adapter only |
| configure | change non-hazardous settings | simulation only until reviewed |
| motion | move motors/axes | simulation only |
| process | heat, cool, pump, dispense, energize | simulation only |
| hazardous_energy | laser, UV-C, high voltage, ionizing radiation, high-energy beam | prohibited in generic adapter |
| medical | patient-contact or clinical function | prohibited; dedicated regulated workflow required |
| emergency_stop | hardware safety path | must be independent of AI and host OS |

## 4. Lifecycle API

An adapter should implement equivalents of:
- `identify()`
- `self_test()`
- `get_capabilities()`
- `get_status()`
- `read_measurements()`
- `simulate(request)`
- `validate_request(request)`
- `execute(request, authorization)` — unavailable in v0.1 reference implementation
- `stop()` — maps to a verified safe-state path only when a real adapter is separately certified
- `close()`

All calls return typed results with timestamps, units, validity, provenance and error codes. Timeouts and malformed data fail closed.

## 5. Authorization contract

A physical operation requires all of:
1. adapter signature and compatibility validation;
2. device identity and firmware match;
3. current calibration and maintenance state;
4. operation within declared device and process limits;
5. independent hardware interlocks healthy;
6. named human operator authorization scoped to one operation and short expiry;
7. complete audit record.

AI may draft a request. AI cannot grant its own authorization, alter device limits, suppress interlocks, or clear an emergency stop.

## 6. Network and protocol support roadmap

Candidate integration families (each needs its own tested adapter):
- USB HID and serial instruments;
- Modbus TCP/RTU and OPC UA for industrial telemetry;
- SCPI for laboratory instruments;
- MQTT for explicitly permissioned telemetry;
- CAN/CANopen for supported embedded devices;
- ROS 2 for robotics simulation and later reviewed robot interfaces;
- vendor SDKs for microscopes, cameras, stages and lab instruments.

Protocol presence does not imply safe write access. Start with read-only discovery and simulated command validation.

## 7. Conformance suite

- metadata/schema validation;
- identity and firmware mismatch rejection;
- unit conversion and dimensional-analysis tests;
- malformed, stale and out-of-range telemetry;
- timeout, disconnect, reconnect and duplicate-message behavior;
- replay determinism;
- privilege and authorization denial;
- interlock-fault and watchdog-fault behavior;
- audit completeness;
- adapter signing and dependency integrity.

## 8. Reference policy

The v0.1 code exposes a simulation adapter and registry only. There is intentionally no generic physical command transport. Hardware adapters must be implemented separately after the device and hazard review is known.
