# Experiment 003 — Multi-Channel Event Observation

**Status:** Simulation only  
**Module:** K2 multi-channel event laboratory

## Objective

Generate independent timestamp streams and compare each stream with a designated
reference. This provides a repeatable test bed for coincidence windows, timing
jitter, event loss, and channel-specific offsets.

## Default channels

| Channel | Offset | Jitter range | Dropout |
|---|---:|---:|---:|
| light_proxy | 0.00 ms | ±0.08 ms | 0% |
| sound_proxy | 0.12 ms | ±0.08 ms | 0% |
| reference | 0.00 ms | ±0.02 ms | 0% |
| noise_probe | 0.35 ms | ±0.18 ms | 10% |

These are deliberately selected software parameters. They are not measured
properties of real sensors.

## Measurement procedure

1. Generate one nominal event per cycle at the selected frequency.
2. Give each channel an independent, reproducible random stream.
3. Apply its configured offset, uniform timing jitter, and dropout probability.
4. Match each reference event to at most one nearest event in the observed stream.
5. Count pairs within the configured absolute coincidence window.
6. Report event counts, paired counts, coincidence fraction, mean delay, sample
   standard deviation, and standard error of the mean.

## Run

```bash
python -m k2_lab.run_experiment_003 --frequency 440 --duration 0.1 --window-ms 0.5 --seed 13
```

Change the seed to explore another deterministic realization. Keep the same seed
when comparing changes to a single model parameter.

## Limits and next work

This experiment is an event-stream software test. It does not model calibrated
detectors, optical carrier waves, acoustic propagation, quantum states, or
causation. A future physical experiment would require a separately reviewed
instrument design, calibration plan, safety assessment, and collected raw data.
