import unittest
from k2_lab.multichannel import (
    generate_event_streams, compare_event_streams, run_multichannel
)


class MultiChannelTests(unittest.TestCase):
    def test_seed_reproduces_all_streams(self):
        self.assertEqual(generate_event_streams(), generate_event_streams())

    def test_channels_have_independent_deterministic_streams(self):
        first = generate_event_streams(seed=13)
        second = generate_event_streams(seed=14)
        self.assertNotEqual(first["light_proxy"], second["light_proxy"])
        self.assertNotEqual(first["sound_proxy"], first["reference"])

    def test_comparison_one_to_one(self):
        result = compare_event_streams([0.0, 1.0, 2.0],
                                       [0.0001, 1.0001], window_ms=0.5)
        self.assertEqual(result["paired_events"], 2)
        self.assertEqual(result["coincidences"], 2)
        self.assertEqual(result["observed_events"], 2)

    def test_bad_inputs_rejected(self):
        with self.assertRaises(ValueError):
            generate_event_streams(frequency_hz=0)
        with self.assertRaises(ValueError):
            compare_event_streams([0.0], [0.0], window_ms=-1)
        with self.assertRaises(ValueError):
            generate_event_streams(channels={"bad":{"jitter_ms":-1}})

    def test_report_labels_simulation_and_channels(self):
        result = run_multichannel()
        self.assertEqual(result["status"], "SIMULATION_ONLY")
        self.assertIn("noise_probe", result["channel_event_counts"])
        self.assertIn("sound_proxy", result["comparisons_to_reference"])


if __name__ == "__main__":
    unittest.main()
