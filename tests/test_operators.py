import unittest

from chip4_elements.operators import (
    as_grid, compare, composite, diffuse, drift_right, exp003, rotate_180,
)


class OperatorTests(unittest.TestCase):
    def setUp(self):
        self.a = as_grid([
            [0, 0, 0, 0, 0],
            [0, 1, 0, 0, 0],
            [0, 0, 2, 0, 0],
            [0, 0, 0, 0.5, 0],
            [0, 0, 0, 0, 0],
        ])

    def test_rejects_non_square_grid(self):
        with self.assertRaises(ValueError):
            as_grid([[1, 2], [3]])

    def test_diffusion_keeps_zero_fixed_boundary(self):
        result = diffuse(self.a)
        self.assertEqual(result[0], (0.0,) * 5)
        self.assertEqual(result[-1], (0.0,) * 5)
        self.assertEqual(result[1][0], 0.0)
        self.assertEqual(result[1][-1], 0.0)

    def test_rotation_180_twice_is_identity(self):
        self.assertEqual(rotate_180(rotate_180(self.a)), self.a)

    def test_right_drift_has_no_wraparound(self):
        edge = as_grid([[0, 0, 0], [0, 0, 1], [0, 0, 0]])
        result = drift_right(edge, 0.2)
        self.assertEqual(result[1][0], 0.0)
        self.assertAlmostEqual(result[1][2], 0.8)

    def test_operator_order_is_noncommutative_for_asymmetric_input(self):
        result = exp003(self.a)
        self.assertGreater(result["metrics"]["l1"], 0.0)
        self.assertGreater(result["metrics"]["max_abs"], 0.0)

    def test_identical_matrices_have_zero_distance(self):
        metrics = compare(self.a, self.a)
        self.assertEqual(metrics["max_abs"], 0.0)
        self.assertEqual(metrics["l1"], 0.0)
        self.assertEqual(metrics["l2"], 0.0)

    def test_composite_order_is_diffusion_then_drift(self):
        self.assertEqual(composite(self.a), drift_right(diffuse(self.a)))


if __name__ == "__main__":
    unittest.main()
