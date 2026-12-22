"""CLI for UG-013 K2 Experiment 004."""
import argparse
import json
from .adaptive_observer import run_adaptive_experiment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frequency", type=float, default=440.0)
    parser.add_argument("--duration", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--search-window-ms", type=float, default=1.0)
    parser.add_argument("--sigma-multiplier", type=float, default=3.0)
    args = parser.parse_args()
    result = run_adaptive_experiment(
        frequency_hz=args.frequency, duration_s=args.duration,
        seed=args.seed, search_window_ms=args.search_window_ms,
        sigma_multiplier=args.sigma_multiplier)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
