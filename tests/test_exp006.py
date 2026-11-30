import unittest

from experiments.exp006_parameter_sensitivity import run


class Exp006Tests(unittest.TestCase):
    def test_default_sweep_has_all_parameter_pairs(self):
        rows = run(steps=2, size=9)
        self.assertEqual(len(rows), 16)
        self.assertEqual(len({(r["alpha"], r["drift"]) for r in rows}), 16)

    def test_generator_inputs_are_not_consumed_by_validation(self):
        rows = run(alphas=(x for x in (0.1, 0.2)),
                   drifts=(x for x in (0.0, 0.1)), steps=1, size=9)
        self.assertEqual(len(rows), 4)
        self.assertEqual({(r["alpha"], r["drift"]) for r in rows},
                         {(0.1, 0.0), (0.1, 0.1), (0.2, 0.0), (0.2, 0.1)})

    def test_rejects_empty_parameter_iterables(self):
        with self.assertRaisesRegex(ValueError, "alphas no puede estar vacío"):
            run(alphas=(), steps=1, size=9)
        with self.assertRaisesRegex(ValueError, "drifts no puede estar vacío"):
            run(drifts=iter(()), steps=1, size=9)

    def test_rejects_non_iterable_and_non_numeric_parameters(self):
        with self.assertRaisesRegex(ValueError, "alphas debe ser un iterable"):
            run(alphas=0.1, steps=1, size=9)
        with self.assertRaisesRegex(ValueError, "cada valor de alphas debe ser numérico"):
            run(alphas=("0.1",), steps=1, size=9)
        with self.assertRaisesRegex(ValueError, "cada valor de drifts debe ser numérico"):
            run(drifts=(True,), steps=1, size=9)

    def test_rejects_non_finite_parameters(self):
        with self.assertRaisesRegex(ValueError, "cada valor de alphas debe ser finito"):
            run(alphas=(float("nan"),), steps=1, size=9)
        with self.assertRaisesRegex(ValueError, "cada valor de drifts debe ser finito"):
            run(drifts=(float("inf"),), steps=1, size=9)

    def test_reflective_boundary_conserves_mass(self):
        rows = run(alphas=(0.1,), drifts=(0.1,), steps=5, size=9)
        self.assertAlmostEqual(rows[0]["mass_fraction"], 1.0, places=10)

    def test_zero_steps_preserves_initial_metrics(self):
        row = run(alphas=(0.1,), drifts=(0.0,), steps=0, size=9)[0]
        self.assertAlmostEqual(row["mass_fraction"], 1.0, places=10)
        self.assertAlmostEqual(row["centroid_dx"], 0.0, places=10)
        self.assertAlmostEqual(row["centroid_dy"], 0.0, places=10)

    def test_rejects_invalid_parameters(self):
        with self.assertRaises(ValueError):
            run(alphas=(0.3,), steps=1)
        with self.assertRaises(ValueError):
            run(drifts=(-0.1,), steps=1)
        with self.assertRaises(ValueError):
            run(steps=-1)
        with self.assertRaises(ValueError):
            run(steps=1.5)
        with self.assertRaises(ValueError):
            run(size=9.5)


if __name__ == "__main__":
    unittest.main()
