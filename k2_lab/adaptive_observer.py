"""Robust pilot calibration and held-out evaluation for K2 Experiment 004."""
import math
import statistics
from .multichannel import _match_delays, compare_event_streams, generate_event_streams


def calibrate_delay_window(reference, observed, search_window_ms=1.0,
                           sigma_multiplier=3.0, min_window_ms=0.05,
                           max_window_ms=2.0):
    """Estimate delay center and robust half-width from pilot event streams.

    Width uses 1.4826 * MAD as a robust scale estimate. Bounds prevent a
    zero-width or unbounded window. This is model calibration, not instrument
    calibration. Keep the search window below half a signal period to reduce
    adjacent-cycle mismatches.
    """
    vals = (search_window_ms, sigma_multiplier, min_window_ms, max_window_ms)
    if not all(math.isfinite(float(v)) for v in vals):
        raise ValueError("Calibration parameters must be finite")
    if search_window_ms < 0 or sigma_multiplier <= 0 or min_window_ms <= 0 or max_window_ms < min_window_ms:
        raise ValueError("Invalid calibration bounds or multiplier")
    delays = _match_delays(reference, observed, search_window_ms)
    if len(delays) < 3:
        raise ValueError("At least three pilot event pairs are required")
    center = statistics.median(delays)
    deviations = [abs(value - center) for value in delays]
    mad = statistics.median(deviations)
    robust_sigma = 1.4826 * mad
    half_width_ms = min(max_window_ms, max(min_window_ms, sigma_multiplier * robust_sigma * 1000.0))
    return {
        "status": "SIMULATION_CALIBRATION",
        "pilot_pairs": len(delays),
        "center_delay_ms": center * 1000.0,
        "mad_ms": mad * 1000.0,
        "estimated_robust_sigma_ms": robust_sigma * 1000.0,
        "half_window_ms": half_width_ms,
    }


def run_adaptive_experiment(frequency_hz=440.0, duration_s=0.1, seed=13,
                            channels=None, reference_channel="reference",
                            search_window_ms=1.0, sigma_multiplier=3.0,
                            min_window_ms=0.05, max_window_ms=2.0):
    """Calibrate on seed, evaluate on an independent held-out seed."""
    if not math.isfinite(frequency_hz) or frequency_hz <= 0:
        raise ValueError("Frequency must be finite and positive")
    if search_window_ms >= 500.0 / frequency_hz:
        raise ValueError("Search window must be less than half the signal period")
    pilot = generate_event_streams(frequency_hz, duration_s, seed, channels)
    heldout = generate_event_streams(frequency_hz, duration_s, seed + 1, channels)
    if reference_channel not in pilot:
        raise ValueError("Reference channel is not configured")
    pilot_ref = pilot[reference_channel]
    test_ref = heldout[reference_channel]
    calibrations, evaluations = {}, {}
    for name, pilot_events in pilot.items():
        if name == reference_channel:
            continue
        calibration = calibrate_delay_window(
            pilot_ref, pilot_events, search_window_ms, sigma_multiplier,
            min_window_ms, max_window_ms)
        calibrations[name] = calibration
        evaluations[name] = compare_event_streams(
            test_ref, heldout[name], calibration["half_window_ms"] * 2.0,
            calibration["center_delay_ms"])
    return {
        "experiment": "UG-013 K2 Experiment 004 — Adaptive Observer",
        "status": "SIMULATION_ONLY",
        "calibration_seed": seed,
        "heldout_seed": seed + 1,
        "search_window_ms": search_window_ms,
        "reference_channel": reference_channel,
        "calibrations": calibrations,
        "heldout_evaluations": evaluations,
        "model_limits": (
            "Pilot and held-out streams are synthetic and independently seeded. "
            "MAD-based windows are algorithm demonstrations, not validated detector "
            "calibration, causal inference, or evidence of physical coupling."
        ),
    }
