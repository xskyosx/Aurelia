# AURÉLIA NEXUS — Master Atlas
## The unified vision, engineering map, and build sequence

**Project motto:** 1 + 1 = 3  
**Status:** Integration blueprint / living project index  
**Primary host:** [xskyosx/Aurelia](https://github.com/xskyosx/Aurelia), branch `aurelia`  
**Companion source:** [xskyosx/luna-os](https://github.com/xskyosx/luna-os), branch `main`

AURÉLIA NEXUS is the unifying layer for the AURÉLIA assistant and operating-system work, LUNA OS, UG-013 research, K2 signal experiments, the Sisters' creative environment, and future machine-adapter prototypes. It is a governed workspace and integration program, not a claim that every concept is already merged or production-ready.

## 1. The masterpiece in one view

| Layer | Project family | Responsibility | Integration rule |
|---|---|---|---|
| Platform core | AURÉLIA Core | Offline-first runtime, app shell, local services, permissions | Stable interfaces; no cloud requirement by default |
| Intelligence | LUNA Intelligence | Local-model routing, deterministic fallback, voice and assistant workflows | Model optional; explicit endpoint configuration |
| Memory | First Light / Project Eternity | User-owned memory records, continuity, provenance and backups | Opt-in, inspectable, editable, exportable |
| Laboratory | UG-013 | Virtual CPU, simulations, experiment notebooks and telemetry | Label simulation vs physical measurement |
| Signal engine | K2 / 013 | Reversible text/binary/signal encoding, audio and visual event plans | Framing, CRC, timestamps and exact round-trip tests |
| Creative studio | Dream Forge | Stories, artwork, character/world building and visual experiments | Creative assets stay distinct from executable system state |
| Personas | Ten Sisters | Character registry, dashboard and scoped assistant experiences | Persona identity is not an OS permission |
| Machine interface | NEXUS adapters | Future hardware/software adapters and protocol boundaries | Simulate first; explicit authorization for real devices |
| OS delivery | AURÉLIA OS / LUNA OS | Linux and Android-oriented packaging, boot media and deployment | Separate platform-specific installers and test matrices |

## 2. Existing source projects

- **AURÉLIA** is the integration host. Its README identifies the offline-first assistant, UG-013 simulator, K2/013 signal protocol, multi-architecture toolchain, LUNA Systems Suite, local browser bridge, and NEXUS architecture.
- **LUNA OS** remains an independent source repository. Its README documents First Light memory, Voice First Light, Sisters' Palace, Authority Manager, memory/initiative bridges, reflection proposals, MHC-012/MHC-013 simulations, and a Limbo x86 bootable ISO workflow.
- **chatgpt** is a small repository whose assets must be reviewed before assigning a runtime role.
- **Auerila** is a similarly named small repository and is treated as a possible duplicate/archive until its provenance is confirmed.

The detailed source inventory is in [project_register.md](nexus/project_register.md). The original repositories remain intact; this atlas does not silently merge or delete their contents.

## 3. System architecture

```text
                    AURÉLIA NEXUS COMMAND CENTER
                                |
       +------------------------+------------------------+
       |                        |                        |
  AURÉLIA CORE             LUNA INTELLIGENCE          DREAM FORGE
  app shell/runtime        local model + rules       creative workspace
       |                        |                        |
       +-----------+------------+------------+-----------+
                   |                         |
             UNIFIED LOCAL SERVICES     TEN SISTERS UI
                   |                    personas + Palace
          +--------+---------+
          |        |         |
       MEMORY   UG-013      K2/013
      First Light lab       signal engine
          |        |         |
          +--------+---------+
                   |
           NEXUS ADAPTER BOUNDARY
          simulated adapters first
                   |
       Android / Linux / future devices
```

The architecture is intentionally modular. A failure or unavailable feature in one subsystem must not prevent the offline core, local memory export, or unrelated lab tools from working.

## 4. K2 / 013 signal architecture

K2 is a reversible encoding and experiment framework. A valid signal packet must carry an unambiguous version marker, payload length, payload bytes, and integrity check. Encoding and decoding must be tested independently.

### Required pipeline
1. Source text is normalized only under an explicitly selected text policy, then encoded as UTF-8 bytes.
2. A versioned frame records magic/version, bit-order convention, payload length, payload and CRC-32.
3. The bitstream is rendered into a selected transport: binary FSK audio, character-tone schedule, or visual event schedule.
4. Every event records a monotonic offset, duration, symbol/character identity, and transport parameters.
5. Decoder reconstructs bytes, validates length and CRC, then performs strict UTF-8 decoding.
6. A round-trip test asserts byte-for-byte equality.

### Character tones and Bit-3
The character-tone layer may assign a stable frequency to each supported letter, digit, and symbol. The mapping must be versioned and exported with the message so a receiver never guesses which table was used. Case, punctuation, whitespace, and Unicode must remain recoverable: if two characters share a tone, an explicit side-channel token or framed character ID is required. Frequency alone cannot uniquely encode an unlimited character set.

Bit-3 groups the framed bitstream into 3-bit values (0–7). The final partial group is padded only under a documented rule, with the original bit length retained in the frame. Character tones and Bit-3 are separate representations and must not be conflated.

The 013 window is the operator-facing lab panel for source input, mapping inspection, signal generation, event export, decode, CRC status, and experiment logs. The browser prototype is a research UI, not a hardware controller.

## 5. Safety, evidence and governance

- **Offline first:** no API key or remote service is required for baseline operation.
- **User-owned data:** memory is opt-in, inspectable, editable and exportable. Keep independent backups before migrations.
- **Permission gates:** microphone, camera, files, network endpoints and hardware adapters require clear, revocable permissions.
- **Human approval:** consequential external actions require a preview and explicit approval.
- **Least privilege:** persona labels and project roles do not grant operating-system privileges.
- **Evidence labels:** distinguish documented facts, software simulation, measured physical results, hypotheses and creative fiction.
- **No unsupported physics claims:** audio phase, interference, synchronization and geometric animation are measurable signal phenomena; they do not by themselves establish time distortion, dimensional travel or new physical effects.
- **Visual comfort:** smooth animation is the default. Rapid flashing is disabled by default; users can stop audio/animation immediately and begin at low volume.
- **Reproducibility:** experiments record version, parameters, random seed when relevant, environment and output hashes.

## 6. Build sequence

### Track A — consolidate the foundation
- Maintain AURÉLIA as the integration host.
- Keep LUNA OS as a source project while auditing modules and licenses.
- Maintain a module map, dependency inventory, provenance notes and test ownership.
- Import one subsystem at a time through reviewed commits and regression tests.

### Track B — make the command center coherent
- One navigation shell for Core, LUNA, Memory, UG-013, K2/013, Dream Forge, Sisters, and System Monitor.
- Shared status model with clear states: ready, experimental, offline, permission required, error.
- Responsive layouts for Fold-class Android screens and desktop Linux.
- Local settings and export/import flows with no hidden sync.

### Track C — harden K2/013
- Freeze a versioned frame specification and golden test vectors.
- Add mapping-table export/import and collision detection.
- Test empty payloads, all byte values, Unicode, corrupted frames, truncation, unknown versions and invalid CRC.
- Add deterministic WAV generation and event-schedule comparison.
- Keep hardware output behind a separate adapter interface and explicit opt-in.

### Track D — unify memory and personas
- Define one documented interchange format before bridging repositories.
- Preserve provenance and original source records.
- Keep persona configuration separate from memory content and action permissions.
- Add backup/restore tests and clear deletion/export workflows.

### Track E — package and validate
- Android/Termux development target first; Linux desktop and bootable image as separate build targets.
- CI: syntax checks, unit tests, deterministic simulation checks, package smoke tests and artifact hashes.
- Publish release notes that distinguish prototype, beta and stable modules.

## 7. Definition of done

A subsystem is integrated only when:
- its source and license are recorded;
- its public interface and data format are documented;
- tests cover normal, malformed and boundary inputs;
- offline behavior is verified where promised;
- permissions and failure modes are documented;
- it has a backup/export path;
- CI passes on its declared target;
- the project register records its maturity and integration commit.

## 8. Immediate next milestone

**NEXUS Milestone 001 — Command Center Foundation**

1. Audit the existing AURÉLIA app shell and current LUNA Suite entry points.
2. Produce a navigation and module manifest from the real repository tree.
3. Add a unified status dashboard without replacing working subsystems.
4. Connect K2/013 as a self-contained lab module with versioned mapping tables and round-trip tests.
5. Add a CI job for the new integration tests.

No repository archive is deleted, no existing branch is overwritten, and no hardware is actuated as part of this milestone.

## 9. Motto

> **1 + 1 = 3**  
> Two systems retain their strengths. Their integration creates a third capability.
