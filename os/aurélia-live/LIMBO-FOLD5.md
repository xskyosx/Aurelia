# Limbo profile — Galaxy Z Fold5

This profile is for testing the AURÉLIA amd64 Debian Live image in Limbo
6.0.1-x86 on an ARM64 Galaxy Z Fold5. Limbo emulates an x86 PC; it does not
run the amd64 guest natively. Expect substantially slower performance than a
desktop hypervisor.

## VM configuration

Create a new VM named `AURELIA-013` and start with:

| Limbo field | Value |
| --- | --- |
| Architecture / guest | x86 (x86_64 if the UI offers it) |
| Machine | PC / default |
| CPU model | Default / qemu64 if selectable |
| CPU cores | 1 |
| RAM | 1536 MB (try 2048 MB only if Android remains responsive) |
| VGA | Standard |
| CD-ROM | Select the generated AURÉLIA ISO |
| Floppy A / B | None |
| Hard disk | None for the first live boot |
| Boot | CD-ROM |
| Network | User / default; optional for first boot |

Limbo 6.0.1's x86 guest build supports x86 and x86_64 guest systems. The
Android app's `x86` suffix identifies the emulated guest family, not the
phone's host CPU. The Fold5 remains an ARM64 host and uses software emulation.

## First boot

1. Copy the ISO into a folder Limbo can access, such as Downloads.
2. In the VM's CD-ROM picker, select the ISO file (not an extracted folder).
3. Set Boot to CD-ROM and save the VM configuration.
4. Start the VM and allow extra time for the first boot.
5. Choose the default/live boot entry. Do not choose an installer.
6. If the display is blank or boot fails, record the last visible message and
   try 1024 MB RAM, Standard VGA, and one CPU core before changing other
   settings.

## Notes

- The initial AURÉLIA image is amd64. Do not select an ARM guest machine.
- No virtual hard disk is needed for a live session; leaving it absent avoids
  accidental installation to a blank virtual disk.
- Limbo's emulation can be slow. A boot that takes several minutes is not by
  itself proof of failure.
- Never attach a physical-device storage path or select an Android storage
  volume as a virtual hard disk.
- This guide does not claim a successful Fold5 boot until one is observed.
