"""Phase comparison for the synthetic K2 waveform model.

This analyzes sampled waveform shape only. It does not alter detector event
timestamps or claim a physical light/sound coupling mechanism.
"""
import math
from .signals import generate_signals


def normalized_correlation(left, right):
    if len(left) != len(right) or not left:
        raise ValueError("Waveforms must be non-empty and have equal length")
    left_mean = sum(left) / len(left)
    right_mean = sum(right) / len(right)
    a = [x - left_mean for x in left]
    b = [x - right_mean for x in right]
    denom_a = math.sqrt(sum(x * x for x in a))
    denom_b = math.sqrt(sum(x * x for x in b))
    if denom_a == 0.0 or denom_b == 0.0:
        raise ValueError("Correlation is undefined for a constant waveform")
    return sum(x * y for x, y in zip(a, b)) / (denom_a * denom_b)


def phase_sweep(frequency_hz=440.0, amplitude=0.70, duration_s=0.1,
                sample_rate_hz=20_000, phases_deg=(0, 90, 180, 270)):
    """Return correlation against a zero-phase reference for each phase."""
    reference = generate_signals(
        frequency_hz, amplitude, duration_s, sample_rate_hz, 0.0
    )["sound_pressure_normalized"]
    results = []
    for phase_deg in phases_deg:
        shifted = generate_signals(
            frequency_hz, amplitude, duration_s, sample_rate_hz,
            math.radians(phase_deg)
        )["sound_pressure_normalized"]
        results.append({
            "phase_degrees": float(phase_deg),
            "correlation_to_zero_phase": normalized_correlation(reference, shifted),
            "ideal_sinusoid_correlation": math.cos(math.radians(phase_deg)),
        })
    return {
        "experiment": "UG-013 K2 Experiment 002",
        "status": "SIMULATION_ONLY",
        "configuration": {
            "frequency_hz": frequency_hz,
            "amplitude_fraction": amplitude,
            "duration_s": duration_s,
            "sample_rate_hz": sample_rate_hz,
        },
        "phase_results": results,
        "interpretation_limit": (
            "This is a numerical comparison of synthetic sine waves. "
            "It is not a measurement of physical synchronization, quantum "
            "behavior, or light-sound interaction."
        ),
    }
