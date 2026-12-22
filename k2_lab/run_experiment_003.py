"""Command-line runner for UG-013 K2 Experiment 003."""
import argparse
import json
from .multichannel import run_multichannel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frequency", type=float, default=440.0)
    parser.add_argument("--duration", type=float, default=0.1)
    parser.add_argument("--window-ms", type=float, default=0.5)
    parser.add_argument("--seed", type=int, default=13)
    args = parser.parse_args()
    result = run_multichannel(args.frequency, args.duration,
                              args.window_ms, args.seed)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
