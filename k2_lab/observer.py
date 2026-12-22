"""Coincidence analysis for synthetic detector timestamps."""
import math
import statistics

def coincidence_report(light_times_s, sound_times_s, window_s):
    if window_s < 0:
        raise ValueError("Coincidence window must be non-negative")
    if not light_times_s or not sound_times_s:
        raise ValueError("Both channels must contain events")
    # Pair each light event with its nearest sound event; each sound event is used once.
    remaining = list(sound_times_s)
    delays = []
    for light_t in light_times_s:
        if not remaining:
            break
        nearest = min(range(len(remaining)), key=lambda i: abs(remaining[i] - light_t))
        sound_t = remaining.pop(nearest)
        delays.append(sound_t - light_t)
    matches = [d for d in delays if abs(d) <= window_s]
    mean = statistics.mean(delays) if delays else 0.0
    sd = statistics.stdev(delays) if len(delays) > 1 else 0.0
    sem = sd / math.sqrt(len(delays)) if delays else 0.0
    return {
        "light_events": len(light_times_s),
        "sound_events": len(sound_times_s),
        "paired_events": len(delays),
        "coincidences": len(matches),
        "coincidence_fraction_of_pairs": len(matches) / len(delays) if delays else 0.0,
        "mean_delay_ms": mean * 1000.0,
        "delay_sample_sd_ms": sd * 1000.0,
        "mean_delay_sem_ms": sem * 1000.0,
        "minimum_delay_ms": min(delays) * 1000.0,
        "maximum_delay_ms": max(delays) * 1000.0,
        "window_ms": window_s * 1000.0,
    }
