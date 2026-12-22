# Experiment 001 — Combined light/sound coincidence baseline

**Status:** SIMULATION ONLY  
**Configuration:** combined; 440 Hz; amplitude 0.70; 100 ms; coincidence window ±0.50 ms; seed 13.

## Model
The light channel is an intensity modulation:
\[
I(t)=I_0[1+A\cos(2\pi f t)]
\]
The sound channel is a normalized acoustic pressure waveform:
\[
p(t)=A\sin(2\pi f t+\phi)
\]
Here, 440 Hz is the modulation/tone frequency, not the optical carrier frequency.

Synthetic detector timestamps are generated once per cycle with independent uniform timing jitter of ±0.08 ms. The nominal sound timestamp offset is 0.12 ms.

A pair is classified as coincident when:
\[
|t_s-t_l|\leq 0.50\text{ ms}
\]

Run the experiment using the command in the README. The script prints the actual deterministic report. Do not treat earlier conversational estimates as measured data; the code is the reproducible specification.

## Limits
No physical detector, laser, microphone, quantum source or spacecraft hardware is connected. This experiment does not test quantum particle-wave duality or prove a physical light-sound interaction.
