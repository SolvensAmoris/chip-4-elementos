import json
import unittest
from pathlib import Path


class TestMetrSourceClaimMatrix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).parents[1] / "examples" / "documentary_cases" / "METR-ANTHROPIC-2026-12.json"
        cls.package = json.loads(path.read_text(encoding="utf-8"))

    def test_matrix_covers_every_claim_source_pair_once(self):
        claims = self.package["doc_claims"]
        sources = self.package["doc_sources"]
        checks = self.package["source_claim_checks"]
        expected = {(c["claim_id"], s["source_id"]) for c in claims for s in sources}
        actual = {(c["claim_id"], c["source_id"]) for c in checks}
        self.assertEqual(len(claims), 17)
        self.assertEqual(len(sources), 8)
        self.assertEqual(len(checks), 136)
        self.assertEqual(len(actual), 136)
        self.assertEqual(actual, expected)
        self.assertEqual(len({c["check_id"] for c in checks}), 136)

    def test_found_checks_have_locators_and_match_declared_relations(self):
        checks = self.package["source_claim_checks"]
        relations = self.package["doc_relations"]
        found = [c for c in checks if c["result"] == "FOUND"]
        relation_pairs = {(r["claim_id"], r["source_id"]) for r in relations}
        found_pairs = {(c["claim_id"], c["source_id"]) for c in found}
        self.assertEqual(len(found), 21)
        self.assertEqual(found_pairs, relation_pairs)
        self.assertTrue(all(c.get("evidence_locator") for c in found))

    def test_unsearched_pairs_remain_explicitly_not_checked(self):
        checks = self.package["source_claim_checks"]
        pending = [c for c in checks if c["result"] == "NOT_CHECKED"]
        self.assertEqual(len(pending), 115)
        self.assertEqual(sum(c["result"] == "NOT_FOUND" for c in checks), 0)
        self.assertTrue(all("NOT_CHECKED" in c.get("notes", "") for c in pending))
        self.assertTrue(all(not c.get("evidence_locator") for c in pending))


if __name__ == "__main__":
    unittest.main()
