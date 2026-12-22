# Experiment 004 — Adaptive Observer

**Status:** Simulation only  
**Module:** K2 adaptive timing observer

## Objective

Demonstrate a two-stage observer that estimates a channel's timing offset and
robust timing spread from a pilot stream, then evaluates the resulting window
on a separately seeded held-out stream.

## Method

1. Generate pilot event streams with a reproducible seed.
2. Match reference and channel events one-to-one within a broad search window.
3. Estimate the delay center using the median.
4. Estimate spread using the median absolute deviation (MAD), scaled by 1.4826.
5. Set the half-window to the scaled robust spread multiplied by a configurable
   factor, bounded by minimum and maximum values.
6. Generate new held-out streams using seed + 1.
7. Evaluate coincidence around the calibrated delay center without reusing events.

The default search window is 1.0 ms, multiplier is 3.0, minimum half-window is
0.05 ms, and maximum half-window is 2.0 ms. The search window must be less than
half the signal period to reduce adjacent-cycle mismatches. These are demonstration
settings, not validated instrument thresholds.

## Run

```bash
python -m k2_lab.run_experiment_004 --frequency 440 --duration 0.1 --seed 13
```

For higher frequencies, reduce `--search-window-ms` so it remains below half
the signal period.

## Observer correction

Experiment 003's matcher uses sorted, monotonic one-to-one matching, reports
unmatched events explicitly, and safely handles an empty channel. This avoids
forcing distant events into artificial pairs when a channel drops detections.

## Limits

This is a software algorithm demonstration. The pilot and held-out streams are
synthetic, and the adaptive window is not physical sensor calibration. No causal
relationship, quantum behavior, or light/sound coupling is demonstrated.
