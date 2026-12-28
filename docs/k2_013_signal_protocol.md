# K2/013 Signal-First Syntax Transducer — Prototype Specification

**Version:** 0.1 (software simulation/export)  
**Research priorities:** exact reconstruction and human learning, measured separately.  
**Status:** experimental software prototype; no physical light/audio actuation.

## Purpose and architecture
K2/013 converts UTF-8 source text into a reversible 013 symbol stream and synchronized light/audio signal plan. The first milestone is lossless transport and deterministic decoding. Syntax-aware analysis and human-learning studies are separate later layers.

1. Capture source as UTF-8 without whitespace normalization.
2. Frame: K2 magic (2 bytes), version (1 byte), payload length (4-byte unsigned big-endian), payload, CRC32 (4-byte big-endian).
3. Encode each byte as six base-3 digits; map trit 0 to symbol 0, trit 1 to symbol 1, trit 2 to symbol 3. Groups representing values above 255 are invalid.
4. Map each symbol to a slot (default 250 ms; allowed 200–2000 ms). Light brightness states: 0→0.00, 1→0.18, 3→0.32. Audio reference frequencies: 0→440 Hz, 1→554.37 Hz, 3→659.25 Hz.
5. Export JSON event plan, CSV light schedule, and mono PCM WAV reference track. No device APIs are invoked.
6. Validate frame, length, version, and CRC32; reconstruct the exact source text.

## Signal semantics and limitations
This prototype exports a digital schedule. It does not demodulate camera/microphone input, calibrate optical color, recover clocks, perform error correction beyond CRC, or control physical devices. WAV is a reference audio track; CSV is a future display-adapter schedule. Brightness values are normalized, not photometrically calibrated. The tone mapping is a carrier convention, not evidence of unconscious decoding or mind programming.

No rapid flicker, strobe, or high-volume audio is specified. Do not connect these schedules to high-intensity emitters or use unattended exposure.

## Human-learning research track
Evaluate learning separately from codec correctness. Any human study must be voluntary, consented, non-clinical, reviewed before recruitment, and use comfortable audio and non-flashing low-intensity visuals with an immediate stop/withdrawal option. Exclude photosensitive participants from visual-stimulation studies. Compare ordinary instruction with explicit symbol/audio association training using preregistered accuracy and retention tests. Do not describe outcomes as mind programming or subliminal installation.

## Acceptance tests
- All byte values 0–255 round-trip through six-trit encoding.
- UTF-8 source text round-trips exactly through framing.
- Invalid symbols, out-of-range groups, malformed lengths, unsupported versions, and CRC failures are rejected.
- Signal plans are deterministic and bounded to 200–2000 ms slots.
- JSON, CSV, and low-amplitude WAV exporters work without hardware access.

## Run
From repository root:

    python3 -m unittest discover -s tests -p 'test_k2_signal.py' -v
    python3 -m k2_signal.cli encode examples/k2_demo.py --out k2-output
    python3 -m k2_signal.cli decode k2-output/source.013 --out recovered.py

The CLI does not execute encoded code.

## Milestones
- M1: byte-exact codec, framing, CRC, deterministic signal export (this prototype).
- M2: optional Python tokenize metadata sidecar, preserving raw-source fidelity.
- M3: simulated channel impairments and error-correction comparison.
- M4: software-only demodulator from synthetic WAV samples; later camera-sensor work needs explicit permissions.
- M5: separately governed human-learning study; no direct mind-programming claims.
