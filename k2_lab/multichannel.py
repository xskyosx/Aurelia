"""Deterministic multi-channel event-stream simulator for K2 Experiment 003."""
import hashlib
import math
import random
import statistics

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
    """Generate independent per-channel event timestamps."""
    if not math.isfinite(frequency_hz) or not math.isfinite(duration_s) or frequency_hz <= 0 or duration_s <= 0:
        raise ValueError("Frequency and duration must be finite and positive")
    config = DEFAULT_CHANNELS if channels is None else channels
    if not config:
        raise ValueError("At least one channel is required")
    period = 1.0 / frequency_hz
    cycle_count = int(math.ceil(duration_s * frequency_hz - 1e-12))
    output = {}
    for name, settings in config.items():
        if not isinstance(name, str) or not name or not isinstance(settings, dict):
            raise ValueError("Channels need non-empty names and settings dictionaries")
        offset = float(settings.get("offset_ms", 0.0)) / 1000.0
        jitter = float(settings.get("jitter_ms", 0.0)) / 1000.0
        dropout = float(settings.get("dropout", 0.0))
        if not all(math.isfinite(v) for v in (offset, jitter, dropout)):
            raise ValueError("Channel settings must be finite")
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


def _match_delays(reference, observed, tolerance_ms, center_ms=0.0):
    """Sorted, monotonic, one-to-one matching within a centered tolerance."""
    tolerance = tolerance_ms / 1000.0
    center = center_ms / 1000.0
    refs, obs = sorted(reference), sorted(observed)
    i = j = 0
    delays = []
    while i < len(refs) and j < len(obs):
        target = refs[i] + center
        if obs[j] < target - tolerance:
            j += 1
            continue
        if obs[j] > target + tolerance:
            i += 1
            continue
        chosen = j
        if j + 1 < len(obs) and obs[j + 1] <= target + tolerance:
            if abs(obs[j + 1] - target) < abs(obs[j] - target):
                chosen = j + 1
        delays.append(obs[chosen] - refs[i])
        j = chosen + 1
        i += 1
    return delays


def compare_event_streams(reference, observed, window_ms=0.5, center_delay_ms=0.0):
    """Count one-to-one event matches inside a centered timing window."""
    values = (window_ms, center_delay_ms)
    if not all(math.isfinite(float(v)) for v in values) or window_ms < 0:
        raise ValueError("Window and center must be finite; window must be non-negative")
    delays = _match_delays(reference, observed, window_ms, center_delay_ms)
    mean = statistics.mean(delays) if delays else None
    sd = statistics.stdev(delays) if len(delays) > 1 else (0.0 if delays else None)
    return {
        "reference_events": len(reference),
        "observed_events": len(observed),
        "coincidences": len(delays),
        "paired_events": len(delays),  # backwards-compatible alias
        "unmatched_reference_events": len(reference) - len(delays),
        "unmatched_observed_events": len(observed) - len(delays),
        "coincidence_fraction_of_reference": len(delays) / len(reference) if reference else 0.0,
        "coincidence_fraction_of_observed": len(delays) / len(observed) if observed else 0.0,
        "mean_delay_ms": mean * 1000.0 if mean is not None else None,
        "delay_sample_sd_ms": sd * 1000.0 if sd is not None else None,
        "mean_delay_sem_ms": (sd / math.sqrt(len(delays)) * 1000.0) if sd is not None and delays else None,
        "window_ms": float(window_ms),
        "center_delay_ms": float(center_delay_ms),
    }


def run_multichannel(frequency_hz=440.0, duration_s=0.1, window_ms=0.5,
                     seed=13, channels=None, reference_channel="reference"):
    streams = generate_event_streams(frequency_hz, duration_s, seed, channels)
    if reference_channel not in streams:
        raise ValueError("Reference channel is not configured")
    reference = streams[reference_channel]
    comparisons = {
        name: compare_event_streams(reference, events, window_ms)
        for name, events in streams.items() if name != reference_channel
    }
    return {
        "experiment": "UG-013 K2 Experiment 003",
        "status": "SIMULATION_ONLY",
        "configuration": {"frequency_hz": frequency_hz, "duration_s": duration_s,
                          "window_ms": window_ms, "seed": seed,
                          "reference_channel": reference_channel},
        "channel_event_counts": {name: len(events) for name, events in streams.items()},
        "comparisons_to_reference": comparisons,
        "model_limits": (
            "Independent software-generated event streams only. Offsets, jitter, and "
            "dropout are selected simulation parameters, not measured instrument "
            "uncertainties. Coincidence does not establish causation or physical coupling."
        ),
    }
