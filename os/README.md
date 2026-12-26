# AURÉLIA OS — Alpha foundation

## Purpose

AURÉLIA OS is a Debian-based, offline-first desktop distribution that brings the
existing AURÉLIA AI core and LUNA Systems Suite into a safe, reproducible live
Linux environment.

This repository already contains an amd64 Debian 13 (Trixie) live image using
XFCE, LightDM, and NetworkManager. Alpha work extends that proven base rather
than replacing it with a new kernel or an untested desktop stack.

## Current alpha baseline

- Base: Debian 13 (Trixie), amd64
- Image type: live bootable ISO; no disk installer in this milestone
- Desktop: XFCE
- Display/login: LightDM
- Network: NetworkManager
- Assistant: existing Python AURÉLIA AI core and LUNA Systems Suite
- Build: Debian live-build, driven by `os/aurélia-live/build.sh`
- CI: GitHub Actions builds the ISO and publishes it as a short-lived workflow artifact

## System layers

1. **Debian base** — kernel, init, packages, device support, security updates.
2. **Live session** — XFCE, LightDM, NetworkManager, session defaults.
3. **AURÉLIA desktop layer** — welcome experience, gallery, launchers, theme,
   and later a dedicated shell/launcher if justified by testing.
4. **AURÉLIA AI core** — offline-first assistant runtime and local integrations.
5. **LUNA Systems Suite** — mission control, local memory tools, symbols and
   bounded experiments.

The initial release keeps these layers loosely coupled so the desktop can
evolve without destabilizing the bootable base.

## Safety boundaries

- Alpha images are live-only. Do not add partitioning, disk formatting, or
  unattended installation to the build.
- Never run a first test on the host's primary installation. Boot the ISO in
  a disposable VM first, then test on spare hardware.
- AI tools must not receive unrestricted root access. Privileged operations
  require a separate, explicit, reviewable permission boundary.
- Local memory remains opt-in and must have a clear user-facing disable/delete
  path.
- Camera, microphone, files, and other device access must be permission-gated.
- Preserve the user's existing Linux installation and data.

## Milestones

### A0 — Reproducible live foundation
- [x] Existing Debian live-build configuration
- [x] AURÉLIA/LUNA launchers included in the live filesystem
- [x] CI preflight checks for required source and package configuration
- [x] CI ISO build completes and artifact is published (workflow run #81)
- [ ] Boot smoke test under QEMU/UEFI and QEMU/BIOS
- [ ] Verify the live desktop and AURÉLIA/LUNA launchers in a VM

### A1 — Desktop identity
- [ ] Consistent Obsidian/violet theme and wallpaper
- [ ] Welcome screen explains live-session limitations
- [ ] Launcher entries and desktop shortcuts verified
- [ ] Accessibility: readable contrast, keyboard navigation, scalable UI

### A2 — Assistant integration
- [ ] Verify AURÉLIA and LUNA launchers in a clean live session
- [ ] Add a status/health panel with read-only system telemetry
- [ ] Document local model setup and offline fallback behavior
- [ ] Audit permission prompts and local-memory controls

### A3 — Installer evaluation
- [ ] Choose and document an installer only after live-session stability
- [ ] Require explicit target-disk confirmation and destructive-action review
- [ ] Test installation and rollback in disposable virtual machines
- [ ] No unattended host-disk changes

## Build and test

From the repository root:

```bash
cd os/aurélia-live
./validate.sh
sudo ./build.sh
```

For the first virtual-machine boot, see [the Limbo testing guide](LIMBO-TESTING.md).

The resulting ISO should be treated as experimental until it has booted
successfully in both BIOS and UEFI virtual machines and its desktop launchers
have been exercised. CI artifact availability alone is not a boot test.

## Release policy

Use dated alpha artifacts until installation, upgrade, security, and recovery
behavior are tested. Do not describe an artifact as stable or production-ready
based solely on a successful image build.
