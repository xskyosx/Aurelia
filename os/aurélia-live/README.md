# AURÉLIA OS — VM bootable foundation

This directory builds the first bootable AURÉLIA OS development image: an
amd64 Debian Live ISO with an XFCE desktop. AURÉLIA's existing Python/LUNA
systems remain user-space software and are not treated as a kernel or hardware
driver.

## Safety and scope

- Build and test in a disposable virtual machine first.
- The image is a **live session**, not an installer.
- It does not partition, format, or install to a host disk.
- Live-session changes are normally ephemeral unless persistence is configured.
- No credentials, personal memory files, API keys, or user data are included.
- No privileged AURÉLIA daemon or hardware actuation is enabled by default.

## Build on Debian or Ubuntu

Install the build dependencies:

```sh
sudo apt update
sudo apt install live-build debootstrap squashfs-tools xorriso \
  isolinux syslinux-common grub-pc-bin grub-efi-amd64-bin mtools dosfstools
```

Then build:

```sh
cd os/aurélia-live
chmod +x build.sh
./build.sh
```

The resulting hybrid ISO is generated in this directory. The first build needs
network access to retrieve Debian packages. Subsequent builds may reuse the
local package cache.

## Boot it in a VM

Create a new **64-bit x86** virtual machine with at least:
- 2 CPU cores
- 4 GiB RAM (8 GiB recommended)
- 25 GiB virtual disk (the live image does not install to it)
- UEFI or BIOS firmware
- Network enabled if you want package downloads

Attach the generated ISO as a virtual optical disk and boot from it. Choose the
live/default entry. Do not select any disk-installation workflow; this
foundation intentionally ships no installer.

QEMU example:

```sh
qemu-system-x86_64 \
  -enable-kvm -m 4096 -smp 2 \
  -cdrom aurelia-live-amd64.hybrid.iso \
  -boot d
```

Replace the ISO filename with the actual filename produced by live-build.
Omit `-enable-kvm` if host virtualization support is unavailable.

## Current design

- Debian stable package repositories
- x86_64 / amd64
- Debian Live boot
- XFCE desktop and LightDM
- NetworkManager
- Firefox ESR
- AURÉLIA identity banner and welcome shortcut

## Next milestones

1. Build the ISO in CI and retain it as a workflow artifact.
2. Boot-test BIOS and UEFI modes under QEMU.
3. Add a signed AURÉLIA package repository and a least-privilege user-space
   integration package for the existing LUNA suite.
4. Design branded desktop defaults and accessibility settings.
5. Evaluate an installer only after repeatable VM boot, upgrade, and recovery
   tests exist.

The build currently tracks Debian's `stable` suite. Before a tagged release,
pin a specific Debian codename and record the package manifest and checksums.

## Android / Limbo test target

For the Samsung Galaxy Z Fold5 running Limbo 6.0.1-x86, see [LIMBO-FOLD5.md](LIMBO-FOLD5.md) for a conservative software-emulation profile. The amd64 guest runs under x86 emulation; performance will be slower than native virtualization. The ISO build itself remains an amd64 image.
