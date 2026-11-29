import unittest

from experiments.exp005_boundary_conditions import (
    diffuse_boundary, drift_boundary, initial_field, run, step, total_mass,
)


class Exp005Tests(unittest.TestCase):
    def test_periodic_diffusion_conserves_mass(self):
        grid = initial_field(9)
        self.assertAlmostEqual(total_mass(diffuse_boundary(grid, boundary="periodic")),
                               total_mass(grid), places=10)

    def test_reflective_diffusion_conserves_mass(self):
        grid = initial_field(9)
        self.assertAlmostEqual(total_mass(diffuse_boundary(grid, boundary="reflect")),
                               total_mass(grid), places=10)

    def test_periodic_drift_conserves_mass(self):
        grid = initial_field(9)
        self.assertAlmostEqual(total_mass(drift_boundary(grid, boundary="periodic")),
                               total_mass(grid), places=10)

    def test_reflective_drift_conserves_mass(self):
        grid = initial_field(9)
        self.assertAlmostEqual(total_mass(drift_boundary(grid, boundary="reflect")),
                               total_mass(grid), places=10)

    def test_open_boundary_can_lose_mass(self):
        grid = initial_field(9)
        result = step(grid, boundary="open")
        self.assertLess(total_mass(result), total_mass(grid))

    def test_run_compares_all_three_boundaries(self):
        records = run(size=9, steps=2)
        self.assertEqual({r["boundary"] for r in records},
                         {"open", "reflect", "periodic"})
        self.assertEqual(len(records), 9)

    def test_rejects_unknown_boundary(self):
        with self.assertRaises(ValueError):
            diffuse_boundary(initial_field(7), boundary="magic")


if __name__ == "__main__":
    unittest.main()
