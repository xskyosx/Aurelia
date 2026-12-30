# AURÉLIA IMAGINE OS — Phase 001 Command Deck

**Status:** Phase 001 command deck and searchable 35-program catalog implemented on the feature branch; review and CI validation pending.  
**First target:** Samsung Galaxy Z Fold5 + Linux desktop compatibility.  
**Visual direction:** Obsidian glass, violet/cyan holographic geometry, restrained motion.  
**Integration host:** AURÉLIA.  
**Source-of-truth policy:** Existing repositories remain authoritative until an audited adapter or migration is accepted.

## Mission

Turn the existing AURÉLIA, LUNA, UG-013, K2/013, Dream Forge, First Light, and NEXUS work into one coherent, offline-first workspace. IMAGINE OS is initially an application and desktop environment built on existing platforms, not a claim that a new kernel or phone firmware has been produced.

## Current repository reality

The AURÉLIA repository already contains:
- A browser Command Center at `site/command-center.html` with an optional loopback Python bridge.
- A Debian 13 amd64 XFCE live-image build under `os/aurélia-live`.
- An Android project and separate Fold5 launcher work under `mobile/android`.
- AURÉLIA AI runtime, LUNA Suite, UG-013 simulator, K2 signal/toolchain modules, tests, and CI workflows.
- The NEXUS master atlas, which defines the integration and governance direction.

The existing Command Center is a browser interface, not yet a full Imagine OS shell. The live ISO is alpha and requires VM boot validation. The Android launcher is a separate app, not replacement firmware.

## System architecture

```text
                 AURÉLIA IMAGINE OS
             Unified Command / Experience Layer
                           |
       +-------------------+-------------------+
       |                   |                   |
  Fold5 Experience    Linux Desktop       Browser Deck
  Android launcher   Debian/XFCE live     PWA / local UI
       |                   |                   |
       +-------------------+-------------------+
                           |
                    NEXUS Service Bus
              module registry / permissions
               events / health / approvals
                           |
     +----------+----------+----------+----------+
     |          |          |          |          |
  AURÉLIA      LUNA      UG-013      K2/013    Dream Forge
  AI Core    Intelligence  Lab       Signals    Creative
     |          |
     +------ First Light Memory ------+
                 user-owned,
              inspectable, opt-in
```

### Module contracts

| Module | Responsibility | Initial integration rule |
|---|---|---|
| AURÉLIA Core | Local assistant and deterministic fallback | Expose a narrow local API; no unrestricted shell execution |
| LUNA Intelligence | Tools, reflection, Sisters/personas | Independent source; integrate through documented adapters |
| First Light | Persistent memory and project context | Opt-in, inspectable, exportable, deletable by the user |
| UG-013 | Educational virtual CPU and lab | Simulation labels; no claims of physical CPU control |
| K2/013 | Reversible encoding, signal planning, decoder | Versioned mappings, CRC, deterministic round-trip tests |
| Dream Forge | Visual and creative workspace | Treat generated assets as project artifacts with provenance |
| NEXUS | Registry, health, permissions, approvals, events | Least privilege; explicit approval for consequential actions |

## Experience principles

1. **One home, many engines.** A single command deck launches and monitors modules without flattening their independent histories.
2. **Offline first.** Core navigation, project registry, local notes, and simulation tools work without a cloud account or API key.
3. **Foldable by design.** Fold5 portrait, unfolded two-pane, and desktop wide layouts share one information architecture.
4. **Holographic, not noisy.** Deep obsidian surfaces, violet/cyan accents, fine orbital geometry, legible typography, reduced-motion support.
5. **Permission before action.** Read-only status by default. File writes, device access, external calls, and privileged actions require scoped permission and user confirmation.
6. **Truthful system status.** Distinguish installed, connected, simulated, unavailable, and not-yet-implemented modules.
7. **Accessible motion.** Smooth transitions by default; no rapid strobing or high-frequency flashing. Respect reduced-motion settings.

## Delivery sequence

### Phase 001 — Command Deck foundation
- [x] Inspect the existing repository structure, Command Center, OS notes, Android notes, and CI workflows.
- [x] Create an isolated feature branch from the current AURÉLIA integration branch.
- [x] Record the architecture, module contracts, platform targets, and safety boundaries.
- [x] Add a machine-readable module manifest with stable IDs, capabilities, status, and launch targets (`imagine_os/modules.json`).
- [x] Add a standalone IMAGINE OS landing surface while preserving the existing Command Center and local bridge.
- [x] Add responsive Fold5 portrait/unfolded and desktop layouts.
- [ ] Add module health states that are sourced from real adapters, never hardcoded as operational.
- [x] Add a standard-library unit test for manifest validity (`tests/test_imagine_os_manifest.py`).
- [ ] Add automated checks for navigation, accessibility basics, and bridge origin restrictions.

### Phase 002 — Fold5 and Linux adapters
- [ ] Audit the Android launcher package, application IDs, permissions, and build workflow.
- [ ] Audit the live-image build and complete QEMU BIOS/UEFI boot smoke tests.
- [ ] Define shared launch intents/deep links and a common module manifest.
- [ ] Keep Android as an app/launcher layer; do not alter Samsung firmware or Knox.

### Phase 003 — Intelligence and memory
- [ ] Define a versioned local API between the Command Deck and AURÉLIA Core.
- [ ] Add LUNA adapters with capability declarations and timeouts.
- [ ] Add First Light controls for inspect/export/disable/delete.
- [ ] Require user confirmation for writes, external network use, and consequential actions.

### Phase 004 — Laboratory and creative tools
- [ ] Connect UG-013 and K2 through typed, testable adapters.
- [ ] Preserve K2 framing, CRC, bit-3 grouping, symbol mapping version, and exact round-trip invariants.
- [ ] Add Dream Forge project/asset workspace and provenance metadata.
- [ ] Keep simulations clearly distinguished from physical measurements.

### Phase 005 — Release hardening
- [ ] Test offline behavior and cold-start recovery.
- [ ] Test Fold5 fold/unfold, rotation, touch targets, and accessibility.
- [ ] Test Linux live session in disposable BIOS and UEFI VMs.
- [ ] Publish signed/checksummed builds only after reproducible CI and manual smoke tests.
- [ ] Keep installation and destructive disk operations out of alpha releases.

## Definition of done for Phase 001

- Existing AURÉLIA tests and workflows remain green.
- The browser Command Center still works in local demo mode and with the existing loopback bridge.
- A module manifest validates against a documented schema.
- The UI is usable on narrow Fold5 portrait, unfolded Fold5, and desktop widths.
- Module state is honest and adapter-backed.
- No existing LUNA source is overwritten or merged without an audit.
- A pull request is reviewed before integration into the `aurelia` branch.

## Immediate next engineering task

Implement the module manifest and Command Deck UI as additive changes on this feature branch. Inspect existing tests and app entry points before editing. Keep the first patch small enough to review and roll back independently.
