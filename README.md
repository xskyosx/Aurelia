# AURÉLIA IMAGINE OS

**Explore the unified workspace:** [Open IMAGINE OS](site/imagine-os.html) · [Browse the 35-program catalog](site/modules.json) · [View the Phase 001 implementation](docs/IMAGINE_OS_PHASE_001.md).

## Project principles

Read the [AURÉLIA founding principles](docs/FOUNDING_PRINCIPLES.md), including the practical decision check for consent, transparency, restraint, and evidence.

# AURÉLIA / UG-013

AURÉLIA is an offline-first assistant and virtual laboratory. The default
runtime is API-key-free and attempts a local model server before falling back
to a deterministic rules-only assistant.

See the [scientific knowledge ledger guide](docs/knowledge_ledger.md) for an offline, evidence-labeled research journal.

See [the offline AI guide](docs/offline_ai.md) for local model setup,
[the local memory guide](docs/local_memory.md) for opt-in persistent
conversation memory, and [the device learning guide](docs/offline_device_learning.md)
for permission-gated camera, microphone, and file handling.

The included UG-013 CPU is an educational simulator; it is not the phone's
physical CPU. Synthetic experiments are software simulations, not physical
measurements.

See the [K2/013 signal-first transducer specification](docs/k2_013_signal_protocol.md)
for reversible source encoding, synchronized signal exports, and offline decoding
(simulation-only; no hardware actuation).

See the [K2 multi-architecture assembler/disassembler guide](docs/k2_multi_arch_toolchain.md)
for ARM64, x86-64, and RISC-V64 assembly, disassembly, and exact binary transport
through the 013 symbol stream.

See the [LUNA Systems Suite guide](docs/luna_suite.md) for the integrated 013
Symbol Lab, bounded LUNA Assembly VM, Project Eternity local memory ledger,
simulation-only Embodiment Bridge, and Mission Control self-check, and read-only
host CPU/memory telemetry.

See the [local browser bridge guide](docs/offline_web_bridge.md) to connect the
deployed Command Center to the Python assistant running on your own device. The
bridge binds only to loopback and requires an explicit browser-origin allowlist.

## Unified platform

The [AURÉLIA NEXUS integration program](docs/nexus/README.md) brings the existing
AURÉLIA, UG-013/MHC, LUNA, science simulations, Hippocratia research concepts,
and machine-adapter architecture into one governed workspace. NEXUS v0.1 is
simulation-first and documents its safety boundaries, hardware reference
schematics, prototype plan, and project integration register.
