import unittest

from experiments.exp004_state_evolution import (
    field_metrics, initial_field, simulate,
)


class Exp004Tests(unittest.TestCase):
    def test_initial_field_is_square_and_asymmetric(self):
        grid = initial_field(11)
        self.assertEqual(len(grid), 11)
        self.assertTrue(all(len(row) == 11 for row in grid))
        self.assertNotEqual(grid, tuple(tuple(reversed(row)) for row in reversed(grid)))

    def test_simulation_records_every_step(self):
        grid = initial_field(9)
        snapshots, rows = simulate(grid, steps=6, snapshot_steps=(0, 2, 6))
        self.assertEqual(len(rows), 7)
        self.assertEqual(sorted(snapshots), [0, 2, 6])
        self.assertEqual(rows[0]["step"], 0)
        self.assertEqual(rows[-1]["step"], 6)

    def test_snapshot_states_are_not_all_identical(self):
        snapshots, _ = simulate(initial_field(11), steps=3, snapshot_steps=(0, 3))
        self.assertNotEqual(snapshots[0], snapshots[3])

    def test_metrics_report_peak_and_centroid(self):
        grid = initial_field(9)
        result = field_metrics(grid, 0)
        self.assertGreater(result["mass"], 0)
        self.assertGreater(result["peak"], 0)
        self.assertGreaterEqual(result["centroid_x"], 0)
        self.assertGreaterEqual(result["centroid_y"], 0)

    def test_rejects_snapshot_outside_run(self):
        with self.assertRaises(ValueError):
            simulate(initial_field(7), steps=2, snapshot_steps=(3,))


if __name__ == "__main__":
    unittest.main()
