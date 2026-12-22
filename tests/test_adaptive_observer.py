import unittest
from k2_lab.adaptive_observer import calibrate_delay_window, run_adaptive_experiment
from k2_lab.multichannel import compare_event_streams, generate_event_streams


class AdaptiveObserverTests(unittest.TestCase):
    def test_calibration_recovers_constant_delay(self):
        reference = [i * 0.01 for i in range(10)]
        observed = [value + 0.0002 for value in reference]
        result = calibrate_delay_window(reference, observed)
        self.assertAlmostEqual(result["center_delay_ms"], 0.2, places=6)
        self.assertGreaterEqual(result["half_window_ms"], 0.05)

    def test_heldout_seed_is_separate_and_repeatable(self):
        first = run_adaptive_experiment()
        second = run_adaptive_experiment()
        self.assertEqual(first, second)
        self.assertEqual(first["heldout_seed"], first["calibration_seed"] + 1)
        self.assertEqual(first["status"], "SIMULATION_ONLY")

    def test_empty_observed_stream_is_reported_not_crash(self):
        result = compare_event_streams([0.0, 1.0], [], 0.5)
        self.assertEqual(result["paired_events"], 0)
        self.assertEqual(result["unmatched_reference_events"], 2)
        self.assertIsNone(result["mean_delay_ms"])

    def test_calibration_rejects_too_few_events(self):
        with self.assertRaises(ValueError):
            calibrate_delay_window([0.0, 1.0], [0.0, 1.0])

    def test_dropout_can_empty_a_channel(self):
        channels = {"reference": {"dropout": 0.0},
                    "empty": {"dropout": 0.999999}}
        streams = generate_event_streams(duration_s=0.001, channels=channels)
        self.assertEqual(streams["empty"], [])


if __name__ == "__main__":
    unittest.main()
