# AURÉLIA OS — Limbo / QEMU test guide

This guide is for testing the experimental amd64 live ISO in Limbo PC Emulator.
It does not install anything onto the Android device's storage or the Linux host.

## 1. Obtain the ISO

1. Open the [AURÉLIA OS GitHub Actions run](https://github.com/xskyosx/Aurelia/actions/runs/51982335099).
2. Under **Artifacts**, download `aurelia-os-amd64-live-iso`.
3. Extract the ZIP archive and locate the `.iso` file.
4. Verify the ISO against the SHA-256 digest shown on the workflow artifact/build record when available.

The workflow artifact is temporary and expires after its configured retention period. Preserve a copy if you want to keep this alpha build.

## 2. Create a disposable virtual machine

Create a new VM in Limbo with these starting values. Limbo's available options vary by version and Android device.

| Setting | Starting value |
| --- | --- |
| Name | AURELIA-OS |
| Architecture | x86_64 |
| Machine | PC / default QEMU PC |
| CPU | qemu64 |
| RAM | 2048 MiB; try 3072–4096 MiB if available |
| Virtual disk | 20 GiB, QCOW2 |
| CD-ROM | Extracted AURÉLIA amd64 ISO |
| Boot order | CD-ROM before hard disk |
| Display | Standard VGA |
| Network | User mode / default user networking |

The virtual disk is currently only a disposable test disk. The current AURÉLIA alpha is live-only and does not contain a disk installer.

## 3. Boot the live system

1. Start the VM with the ISO attached.
2. Choose the live boot entry if a boot menu appears.
3. Allow the desktop to start. The image uses Debian 13 (Trixie), XFCE, LightDM, and NetworkManager.
4. Check basic display, keyboard, mouse, terminal, and network behavior.
5. Open the AURÉLIA/LUNA launchers and record any errors. The assistant's model/backend setup may require separate configuration.

If the VM fails to boot, record the Limbo version, selected machine/architecture, boot mode, and the last visible error. Try a compatible x86_64 PC machine profile before changing the ISO.

## 4. Installation status

**Installation to the virtual hard disk is not available in this alpha.** Do not expect a graphical installer or attempt manual partitioning from this image. The live-only package guard intentionally excludes installer and partitioning components.

The next installer milestone must be designed and tested separately. It should:
- show the target disk model and capacity;
- require an explicit target-disk selection and typed confirmation;
- clearly warn that all data on the selected virtual disk will be erased;
- refuse ambiguous or unsupported disk layouts;
- install a bootloader only to the confirmed target;
- provide a final summary before any destructive operation.

Until that work is complete, use Limbo only for live-session testing. Never point experimental installation steps at a physical device or the host's primary disk.
