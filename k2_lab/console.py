"""Dependency-free ASCII observation console for the K2 teaching model."""
import argparse
from .run_experiment import run
from .phase_analysis import phase_sweep
from .signals import generate_signals


def sparkline(values, width=64, height=13):
    if not values:
        return "(no samples)"
    if width < 2 or height < 3:
        raise ValueError("width must be >= 2 and height must be >= 3")
    count = min(width, len(values))
    sampled = [values[round(i * (len(values) - 1) / (count - 1))]
               for i in range(count)]
    low, high = min(sampled), max(sampled)
    span = high - low or 1.0
    rows = [[" " for _ in range(count)] for _ in range(height)]
    for x, value in enumerate(sampled):
        y = round((high - value) / span * (height - 1))
        rows[y][x] = "*"
    return "\n".join("".join(row).rstrip() for row in rows)


def render_console(frequency=440.0, amplitude=0.70, duration=0.1,
                   window_ms=0.50, seed=13):
    signals = generate_signals(frequency, amplitude, duration)
    baseline = run("combined", frequency, amplitude, duration,
                   window_ms, seed, 0.0)
    phases = phase_sweep(frequency, amplitude, duration)
    coincidence = baseline["coincidence"]
    lines = [
        "UG-013 / AURELIA — K2 OBSERVATION CONSOLE",
        "SIMULATION ONLY | standard-library Python | no physical sensors",
        "",
        "LIGHT INTENSITY (relative)",
        sparkline(signals["light_intensity_relative"]),
        "",
        "SOUND PRESSURE (normalized)",
        sparkline(signals["sound_pressure_normalized"]),
        "",
        "COINCIDENCE OBSERVER",
        "  light events: {0}".format(coincidence["light_events"]),
        "  sound events: {0}".format(coincidence["sound_events"]),
        "  paired events: {0}".format(coincidence["paired_events"]),
        "  coincidences: {0}".format(coincidence["coincidences"]),
        "  mean delay: {0:.6f} ms".format(coincidence["mean_delay_ms"]),
        "  sample SD: {0:.6f} ms".format(coincidence["delay_sample_sd_ms"]),
        "  SEM: {0:.6f} ms".format(coincidence["mean_delay_sem_ms"]),
        "",
        "EXPERIMENT 002 — WAVEFORM PHASE SWEEP",
        "  phase | measured correlation | ideal cosine",
    ]
    for item in phases["phase_results"]:
        lines.append("  {0:>5.0f} | {1:>20.6f} | {2:>13.6f}".format(
            item["phase_degrees"], item["correlation_to_zero_phase"],
            item["ideal_sinusoid_correlation"]))
    lines.extend([
        "",
        "CAUTION: coincidence timestamps and phase sweep are separate models.",
        "No quantum effect or physical light/sound coupling is demonstrated.",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frequency", type=float, default=440.0)
    parser.add_argument("--amplitude", type=float, default=0.70)
    parser.add_argument("--duration", type=float, default=0.1)
    parser.add_argument("--window-ms", type=float, default=0.50)
    parser.add_argument("--seed", type=int, default=13)
    args = parser.parse_args()
    print(render_console(args.frequency, args.amplitude, args.duration,
                         args.window_ms, args.seed))


if __name__ == "__main__":
    main()
