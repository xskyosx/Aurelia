# AURÉLIA OS — Fold5 Edition

Obsidian launcher experience for the Samsung Galaxy Z Fold5 (SM-F946U).

This is an Android launcher layered over Samsung firmware, **not** a bootable ROM, replacement kernel, or Odin-flashable package. It leaves the bootloader, firmware, recovery, and Knox untouched.

## Obsidian experience

- Adaptive Compose home layout for the Fold5 cover and inner displays.
- Live clock and date, subtle starfield/aurora artwork, glass-like panels, and the Obsidian palette.
- Luna companion room with an original moonlit vector avatar, in-app message bubbles, and a Fold-aware presentation.
- Offline companion prototype with clearly labelled local responses; live AI is not enabled and requires a secure provider connection.
- Hidden Luna After Dark developer Easter egg: tap the AURÉLIA build label seven times in AURÉLIA Studio to reveal the private nocturne portrait room. It contains non-explicit mature ambience and local vector artwork.
- Quick shortcuts to Camera, Display, Network, and Android Settings.
- Installed-app library with real app icons, search, and Social / Media / Tools filters.
- Clearly labelled AURÉLIA Studio button on the home screen, with Ice, Violet, and Mint accent lights plus Aurora, Midnight, and Nebula illustrated wallpaper moods. Accent and wallpaper selections are saved on-device and restored when the launcher is reopened.
- System shortcut links for display, notifications, battery, privacy, and Android Settings.
- No root, accessibility service, device-admin, or privileged permissions.

## Build

Requires JDK 17 and Android SDK Platform 35.

```bash
cd mobile/android
gradle assembleDebug
```

APK output: `app/build/outputs/apk/debug/app-debug.apk` (version 0.4.0).

The Luna chat prototype currently keeps messages in the active screen session only; it does not upload chat content or claim to be connected to a live model. Studio appearance preferences are stored locally in the app's private preferences.

Install with:

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

Then press Home and choose **AURÉLIA OS**. Android may offer “Always” to make it the default launcher. You can switch back through Settings → Apps → Default apps → Home app.

## Fold5 notes

The layout reflows according to the available window width. Samsung still controls the lock screen, status/navigation bars, taskbar, edge panels, Settings internals, and privileged system surfaces. A launcher cannot replace those protected One UI components without platform-level privileges.

## Safety and privacy

The launcher does not modify boot partitions, firmware, Knox state, bootloader state, or recovery. It queries only activities that declare the standard launcher intent. App names and icons are read locally from Android's PackageManager.
