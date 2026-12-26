# AURÉLIA OS — Fold5 Edition

Obsidian launcher foundation for the Samsung Galaxy Z Fold5 (SM-F946U).

This is an Android launcher application layered over the existing Samsung firmware. It is **not** a bootable ROM, replacement kernel, or Odin-flashable package. The US carrier variant's locked bootloader remains untouched.

## First milestone

- Native Kotlin + Jetpack Compose launcher
- HOME role entry so Android can offer AURÉLIA as the default Home app
- Adaptive app grid for cover and inner display widths
- Installed-app discovery through launcher-intent package visibility
- Obsidian palette: near-black surfaces, silver typography, restrained blue accents
- No root, accessibility service, device-admin, or privileged permissions

## Build

Requires JDK 17 and Android SDK Platform 35.

```bash
cd mobile/android
gradle assembleDebug
```

APK output: `app/build/outputs/apk/debug/app-debug.apk`

Install with:

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Then press Home and choose **AURÉLIA OS**. Android may offer “Always” to make it the default launcher. You can switch back through Settings → Apps → Default apps → Home app.

## Fold5 notes

The layout adapts to the available window width, so it reflows between the narrow cover screen and wide inner display. Samsung's One UI taskbar, edge panels, status/navigation bars, lock screen, Settings, and privileged system surfaces remain Samsung-controlled. Later milestones can add AURÉLIA Gallery, Files, theme assets, and Luna assistant modules as separate APKs.

## Safety

The launcher does not alter boot partitions, firmware, Knox state, bootloader state, or recovery. It does not request broad package visibility; it queries only activities that declare the standard launcher intent.
