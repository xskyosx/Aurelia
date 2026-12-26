# AURÉLIA OS — Limbo installer alpha plan

## Scope

This milestone adds an interactive installer for the amd64 Debian 13 (Trixie)
live image, tested first in a disposable Limbo virtual machine. It is not an
installer for the host computer and must never be described as one.

The currently published live image remains live-only. This document records
the implementation gate; it does not claim that an installer is already
present in the ISO.

## Proposed implementation

Evaluate Debian's packaged Calamares installer (and Debian's matching
`calamares-settings-debian` package) as the first installer framework.
Keep AURÉLIA-specific settings in this repository rather than silently
depending on Debian branding defaults. Confirm the module list, target
filesystem layout, bootloader behavior, and live-user copy strategy against
the exact Debian Trixie package versions before enabling it in an ISO build.

Debian Trixie currently publishes Calamares 3.3.14-1 and
calamares-settings-debian 13.0.13-1. These packages are candidates, not yet
approved integration dependencies.

## Mandatory safety gates

- Installer is launched only by an explicit desktop action; never auto-start.
- The installer must show every candidate block device with model, capacity,
  and device path before any partitioning step.
- The user must explicitly select the Limbo virtual disk; no preselected
  destructive target and no automatic "erase disk" path.
- Require a second, typed confirmation that names the selected device and
  states that its contents will be destroyed.
- Refuse to continue if the selected target is mounted, is the live-media
  device, cannot be identified, or changes identity between review and apply.
- Do not run partitioning commands from a shell wrapper or background service.
- Never add unattended install, automatic disk selection, or host-side disk
  access. The guest can only protect what it can identify; Limbo must be
  configured with a disposable virtual disk and no host block-device
  passthrough.
- Preserve the live-only build until installer config and VM tests pass.
- Keep the existing preflight guard in place until the installer is reviewed.

## Limbo acceptance test

1. Create or snapshot a disposable Limbo VM; attach a separate blank virtual
   disk of at least 25 GiB and keep the ISO as the optical boot device.
2. Confirm the guest sees the expected virtual disk and no host block devices.
3. Launch the installer manually and verify disk identity/capacity display.
4. Cancel at the final review screen; verify no partition table or filesystem
   changed.
5. Repeat on a fresh disposable disk and complete the installation.
6. Detach the ISO, boot from the virtual disk, and verify XFCE, networking,
   AURÉLIA and LUNA launchers.
7. Repeat after a failed/interrupted install and document recovery behavior.

## Current status

- [x] User-confirmed live ISO boot in Limbo.
- [ ] Confirm Limbo has a separate disposable virtual disk attached.
- [ ] Audit Calamares modules and Debian Trixie configuration.
- [ ] Implement branded configuration and desktop launcher.
- [ ] Add installer-only packages to a separate build profile.
- [ ] Build and inspect the ISO.
- [ ] Run cancellation and successful-install acceptance tests in Limbo.

Until these gates pass, continue to use the current ISO as a live session only.
