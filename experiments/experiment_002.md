# Experiment 002 — Synthetic Waveform Phase Sweep

**Status:** Simulation only  
**Module:** K2 waveform analysis  
**Purpose:** Compare sine waves at selected phase offsets against a zero-phase reference.

## Model

The sound-pressure teaching signal is

\[
p(t,\phi)=A\sin(2\pi f t+\phi)
\]

For each phase offset, the program calculates the normalized Pearson correlation
between the shifted waveform and the zero-phase reference. For ideal, equally
sampled sinusoids spanning complete cycles, the expected correlation is
\(\cos(\phi)\).

## Default configuration

- Frequency: 440 Hz
- Amplitude: 0.70 (normalized)
- Duration: 0.1 s
- Sample rate: 20,000 samples/s
- Phase offsets: 0°, 90°, 180°, 270°

## Expected interpretation

The correlations should be near +1, 0, -1, and 0 respectively. Small numerical
differences can arise from finite sampling and the observation window.

## Limits

This is a mathematical comparison of generated arrays. It is not an optical
carrier simulation, a physical detector measurement, evidence of quantum
behavior, or proof of light-sound coupling. The phase sweep does not modify
Experiment 001's synthetic event timestamps; those are separate models.
