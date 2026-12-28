"""Safe offline signal-plan and WAV/CSV exporters; no hardware actuation."""
from __future__ import annotations
import csv, json, math, struct, wave
from pathlib import Path

SYMBOL_TO_TONE_HZ = {"0": 440.0, "1": 554.37, "3": 659.25}
SYMBOL_TO_BRIGHTNESS = {"0": 0.0, "1": 0.18, "3": 0.32}

def build_signal(symbols: str, slot_ms: int = 250, sample_rate: int = 8000) -> dict:
    """Build a deterministic, timestamped dual-channel signal plan."""
    if not isinstance(symbols, str) or not symbols or any(s not in SYMBOL_TO_TONE_HZ for s in symbols):
        raise ValueError("symbols must be a non-empty string containing only 0, 1, and 3")
    if not 200 <= slot_ms <= 2000:
        raise ValueError("slot_ms must be between 200 and 2000 ms")
    if not 4000 <= sample_rate <= 48000:
        raise ValueError("sample_rate must be between 4000 and 48000 Hz")
    events = []
    for index, symbol in enumerate(symbols):
        events.append({"index": index, "start_ms": index * slot_ms, "duration_ms": slot_ms,
            "symbol": symbol, "light_brightness": SYMBOL_TO_BRIGHTNESS[symbol],
            "audio_frequency_hz": SYMBOL_TO_TONE_HZ[symbol]})
    return {"protocol": "K2/013", "version": 1, "mode": "simulation_export_only",
        "slot_ms": slot_ms, "sample_rate_hz": sample_rate, "symbol_count": len(symbols),
        "duration_ms": len(symbols) * slot_ms,
        "light_channel": "slow low-brightness state; no strobe",
        "audio_channel": "frequency-coded sine tone; low default amplitude", "events": events}

def write_signal_json(plan: dict, path: str | Path) -> None:
    Path(path).write_text(json.dumps(plan, indent=2) + "\\n", encoding="utf-8")

def write_light_csv(plan: dict, path: str | Path) -> None:
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["index", "start_ms", "duration_ms", "symbol", "light_brightness"])
        writer.writeheader()
        for event in plan["events"]:
            writer.writerow({key: event[key] for key in writer.fieldnames})

def write_wav(plan: dict, path: str | Path, amplitude: float = 0.08) -> None:
    """Write an audio reference track; amplitude is capped for output headroom."""
    if not 0.0 < amplitude <= 0.10:
        raise ValueError("amplitude must be greater than 0 and at most 0.10")
    rate = int(plan["sample_rate_hz"]); slot_seconds = int(plan["slot_ms"]) / 1000.0
    samples_per_slot = round(rate * slot_seconds)
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1); output.setsampwidth(2); output.setframerate(rate)
        for event in plan["events"]:
            frequency = float(event["audio_frequency_hz"]); samples = bytearray()
            fade_len = max(1, int(rate * 0.01))
            for n in range(samples_per_slot):
                fade = min(1.0, n / fade_len, (samples_per_slot - n - 1) / fade_len)
                value = int(32767 * amplitude * max(0.0, fade) * math.sin(2 * math.pi * frequency * n / rate))
                samples.extend(struct.pack("<h", value))
            output.writeframesraw(samples)
