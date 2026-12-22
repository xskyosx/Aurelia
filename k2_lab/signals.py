"""Synthetic signal generators for the K2 teaching model."""
import math
import random

def generate_signals(frequency_hz=440.0, amplitude=0.70, duration_s=0.1,
                     sample_rate_hz=20_000, phase_rad=0.0):
    if frequency_hz <= 0 or duration_s <= 0 or sample_rate_hz <= 0:
        raise ValueError("Frequency, duration and sample rate must be positive")
    if not 0.0 <= amplitude <= 1.0:
        raise ValueError("Amplitude must be between 0 and 1")
    count = int(duration_s * sample_rate_hz)
    times = [i / sample_rate_hz for i in range(count)]
    light = [1.0 + amplitude * math.cos(2 * math.pi * frequency_hz * t) for t in times]
    sound = [amplitude * math.sin(2 * math.pi * frequency_hz * t + phase_rad) for t in times]
    return {"times_s": times, "light_intensity_relative": light,
            "sound_pressure_normalized": sound}

def synthetic_detection_events(frequency_hz=440.0, duration_s=0.1,
                               sound_delay_s=0.00012, jitter_s=0.00008, seed=13):
    """One synthetic event per cycle on each channel, with independent uniform timing jitter."""
    if frequency_hz <= 0 or duration_s <= 0 or jitter_s < 0:
        raise ValueError("Invalid event-generation parameter")
    rng = random.Random(seed)
    period = 1.0 / frequency_hz
    count = int(math.ceil(duration_s * frequency_hz - 1e-12))
    light = []
    sound = []
    for n in range(count):
        nominal = n * period
        if nominal >= duration_s:
            break
        light.append(nominal + rng.uniform(-jitter_s, jitter_s))
        sound.append(nominal + sound_delay_s + rng.uniform(-jitter_s, jitter_s))
    return light, sound
