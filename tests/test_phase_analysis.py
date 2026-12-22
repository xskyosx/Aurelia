import unittest
from k2_lab.phase_analysis import normalized_correlation, phase_sweep
from k2_lab.console import render_console, sparkline


class PhaseAnalysisTests(unittest.TestCase):
    def test_phase_sweep_matches_ideal_cosine(self):
        result = phase_sweep()
        rows = result["phase_results"]
        self.assertEqual([row["phase_degrees"] for row in rows],
                         [0.0, 90.0, 180.0, 270.0])
        for row in rows:
            self.assertAlmostEqual(row["correlation_to_zero_phase"],
                                   row["ideal_sinusoid_correlation"], places=2)

    def test_correlation_rejects_constant_signal(self):
        with self.assertRaises(ValueError):
            normalized_correlation([1, 1, 1], [2, 2, 2])

    def test_console_is_labeled_as_simulation(self):
        output = render_console()
        self.assertIn("SIMULATION ONLY", output)
        self.assertIn("EXPERIMENT 002", output)
        self.assertIn("No quantum effect", output)

    def test_sparkline(self):
        output = sparkline([0, 1, 0], width=3, height=3)
        self.assertEqual(len(output.splitlines()), 3)


if __name__ == "__main__":
    unittest.main()
