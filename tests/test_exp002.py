import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
import exp002_triad as exp


class EXP002Tests(unittest.TestCase):
    def test_bridge_uses_c_as_shared_reference_in_generator(self):
        r = exp.analyze_case("bridge")
        first = r["rows"][0]
        self.assertLess(first["AB"]["plv"], first["AC"]["plv"])
        self.assertLess(first["AB"]["plv"], first["BC"]["plv"])
        self.assertLess(r["bridge_ablation"]["AC_plv_without_C"], r["bridge_ablation"]["AC_plv_with_C"])
        self.assertLess(r["bridge_ablation"]["BC_plv_without_C"], r["bridge_ablation"]["BC_plv_with_C"])

    def test_perturber_preserves_ab_and_changes_c_edges(self):
        r = exp.analyze_case("perturber")
        c = r["pair_changes"]
        self.assertLess(abs(c["AB"]["ratio_delta"]), 0.02)
        self.assertGreater(abs(c["AC"]["ratio_delta"]), 0.10)
        self.assertGreater(abs(c["BC"]["ratio_delta"]), 0.10)
        self.assertEqual(r["mensis_reason"], "dual_edge_C")

    def test_mediator_c_precedes_ab_transition(self):
        r = exp.analyze_case("mediator")
        self.assertEqual(r["C_lead_time"], 1200.0)
        self.assertLess(r["mensis_time"], r["AB_transition_time"])

    def test_closure_is_nonnegative_and_finite(self):
        for name in ("bridge", "perturber", "mediator"):
            for row in exp.analyze_case(name)["rows"]:
                self.assertGreaterEqual(row["E"], 0)
                self.assertLess(row["E"], float("inf"))

    def test_seed_is_reproducible(self):
        a, b = exp.analyze_case("bridge"), exp.analyze_case("bridge")
        self.assertEqual(a["rows"][0]["E"], b["rows"][0]["E"])


if __name__ == "__main__":
    unittest.main()
