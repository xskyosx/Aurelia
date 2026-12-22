"""Deterministic multi-channel event-stream simulator for K2 Experiment 003."""
import hashlib
import random
import statistics
import math


DEFAULT_CHANNELS = {
    "light_proxy": {"offset_ms": 0.00, "jitter_ms": 0.08, "dropout": 0.00},
    "sound_proxy": {"offset_ms": 0.12, "jitter_ms": 0.08, "dropout": 0.00},
    "reference": {"offset_ms": 0.00, "jitter_ms": 0.02, "dropout": 0.00},
    "noise_probe": {"offset_ms": 0.35, "jitter_ms": 0.18, "dropout": 0.10},
}


def _channel_seed(seed, name):
    digest = hashlib.sha256((str(seed) + ":" + name).encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


def generate_event_streams(frequency_hz=440.0, duration_s=0.1, seed=13,
                           channels=None):
    """Generate independent per-channel event timestamps.

    Each channel gets its own deterministic RNG. Dropout is applied per cycle.
    Offsets and jitter are model parameters, not calibrated sensor properties.
    """
    if frequency_hz <= 0 or duration_s <= 0:
        raise ValueError("Frequency and duration must be positive")
    config = DEFAULT_CHANNELS if channels is None else channels
    if not config:
        raise ValueError("At least one channel is required")
    period = 1.0 / frequency_hz
    cycle_count = int(math.ceil(duration_s * frequency_hz - 1e-12))
    output = {}
    for name, settings in config.items():
        if not isinstance(name, str) or not name:
            raise ValueError("Channel names must be non-empty strings")
        offset = float(settings.get("offset_ms", 0.0)) / 1000.0
        jitter = float(settings.get("jitter_ms", 0.0)) / 1000.0
        dropout = float(settings.get("dropout", 0.0))
        if jitter < 0 or not 0.0 <= dropout < 1.0:
            raise ValueError("Jitter must be non-negative and dropout in [0, 1)")
        rng = random.Random(_channel_seed(seed, name))
        events = []
        for cycle in range(cycle_count):
            nominal = cycle * period + offset
            if nominal >= duration_s:
                continue
            if rng.random() < dropout:
                continue
            event = nominal + rng.uniform(-jitter, jitter)
            if 0.0 <= event < duration_s:
                events.append(event)
        output[name] = events
    return output


def compare_event_streams(reference, observed, window_ms=0.5):
    """Nearest-neighbor one-to-one matching against a reference event stream."""
    if window_ms < 0:
        raise ValueError("Coincidence window must be non-negative")
    if not reference or not observed:
        raise ValueError("Both event streams must contain events")
    remaining = list(observed)
    delays = []
    for ref_time in reference:
        if not remaining:
            break
        index = min(range(len(remaining)),
                    key=lambda i: abs(remaining[i] - ref_time))
        delays.append(remaining.pop(index) - ref_time)
    matches = [delay for delay in delays if abs(delay) <= window_ms / 1000.0]
    mean = statistics.mean(delays) if delays else 0.0
    sd = statistics.stdev(delays) if len(delays) > 1 else 0.0
    return {
        "reference_events": len(reference),
        "observed_events": len(observed),
        "paired_events": len(delays),
        "coincidences": len(matches),
        "coincidence_fraction_of_pairs": len(matches) / len(delays) if delays else 0.0,
        "mean_delay_ms": mean * 1000.0,
        "delay_sample_sd_ms": sd * 1000.0,
        "mean_delay_sem_ms": (sd / math.sqrt(len(delays)) * 1000.0) if delays else 0.0,
        "window_ms": float(window_ms),
    }


def run_multichannel(frequency_hz=440.0, duration_s=0.1, window_ms=0.5,
                     seed=13, channels=None, reference_channel="reference"):
    streams = generate_event_streams(frequency_hz, duration_s, seed, channels)
    if reference_channel not in streams:
        raise ValueError("Reference channel is not configured")
    reference = streams[reference_channel]
    comparisons = {}
    for name, events in streams.items():
        if name == reference_channel:
            continue
        comparisons[name] = compare_event_streams(reference, events, window_ms)
    return {
        "experiment": "UG-013 K2 Experiment 003",
        "status": "SIMULATION_ONLY",
        "configuration": {
            "frequency_hz": frequency_hz,
            "duration_s": duration_s,
            "window_ms": window_ms,
            "seed": seed,
            "reference_channel": reference_channel,
        },
        "channel_event_counts": {name: len(events) for name, events in streams.items()},
        "comparisons_to_reference": comparisons,
        "model_limits": (
            "Independent software-generated event streams only. Offsets, jitter, "
            "and dropout are chosen simulation parameters, not measured instrument "
            "uncertainties. Coincidence does not establish causation or physical coupling."
        ),
    }
