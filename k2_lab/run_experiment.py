"""Run a deterministic synthetic K2 light/sound coincidence experiment."""
import argparse
import json
from .signals import generate_signals, synthetic_detection_events
from .observer import coincidence_report

def run(mode="combined", frequency=440.0, amplitude=0.70, duration=0.1,
        window_ms=0.50, seed=13, phase_deg=0.0):
    if mode not in {"combined", "light", "sound"}:
        raise ValueError("mode must be combined, light, or sound")
    signals = generate_signals(frequency, amplitude, duration,
                               phase_rad=phase_deg * 3.141592653589793 / 180.0)
    light_events, sound_events = synthetic_detection_events(
        frequency, duration, seed=seed)
    if mode == "light":
        sound_events = light_events[:]
    elif mode == "sound":
        light_events = sound_events[:]
    report = coincidence_report(light_events, sound_events, window_ms / 1000.0)
    return {
        "experiment": "UG-013 K2 Experiment 001",
        "status": "SIMULATION_ONLY",
        "configuration": {
            "mode": mode, "frequency_hz": frequency, "amplitude_fraction": amplitude,
            "duration_s": duration, "sample_rate_hz": 20000,
            "coincidence_window_ms": window_ms, "seed": seed,
            "sound_nominal_delay_ms": 0.12, "independent_uniform_jitter_ms": 0.08,
            "phase_degrees": phase_deg,
        },
        "waveform_samples": len(signals["times_s"]),
        "coincidence": report,
        "uncertainty_note": (
            "Jitter is a synthetic model assumption, not calibrated instrument uncertainty. "
            "SEM describes this generated paired-event sample only."
        ),
        "interpretation_limit": (
            "Shared modulation/tone frequency and synthetic timestamp coincidence do not "
            "demonstrate quantum behavior, entanglement, or physical light-sound coupling."
        ),
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="combined", choices=["combined", "light", "sound"])
    parser.add_argument("--frequency", type=float, default=440.0)
    parser.add_argument("--amplitude", type=float, default=0.70)
    parser.add_argument("--duration", type=float, default=0.1)
    parser.add_argument("--window-ms", type=float, default=0.50)
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--phase-deg", type=float, default=0.0)
    args = parser.parse_args()
    result = run(args.mode, args.frequency, args.amplitude, args.duration,
                 args.window_ms, args.seed, args.phase_deg)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
