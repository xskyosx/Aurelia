# K2 Signal Lab for Android

A first Android proof-of-concept for the K2/013 reversible source-text codec.

## Build

Requires JDK 17, Android SDK platform 35, and Gradle 8.9:

```bash
gradle assembleDebug
```

APK output: `app/build/outputs/apk/debug/app-debug.apk`.

## Demo

1. Paste source text into the editor.
2. Tap **Encode Source** to create a K2 frame, convert its bytes to six base-3 symbols each, and display the 013 stream.
3. Tap **Decode + Verify** to validate frame length and CRC32 and recover the exact source text.
4. Tap **Play Slow Signal** to step through symbols as slow screen brightness levels. Optional quiet audio beeps are available.

Playback is a visual/audio representation of data symbols only. It does not control a flashlight or external hardware and makes no claims about influencing or programming minds.

Build automation installs Android platform 35 and build-tools 35.0.0 before assembling the debug package.
