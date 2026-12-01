import json
import unittest
from pathlib import Path

from chip4_elements.epistemic_contract.states import ValidationStatus
from chip4_elements.epistemic_contract.validator import validate_record


class EXP002ContractTests(unittest.TestCase):
    def test_chip_validates_scope_without_authorizing_scientific_conclusion(self):
        root = Path(__file__).resolve().parents[1]
        record = json.loads((root / "docs/EXP-002-contract.json").read_text(encoding="utf-8"))
        report = validate_record(record)
        self.assertEqual(report.status, ValidationStatus.VALID, report.issues)
        self.assertEqual(record["outcome"]["value"], "INDETERMINATE")
        self.assertEqual(record["authorization"]["authorized_by"], "NO_SOLICITADA")
        self.assertEqual(record["evidence"]["analysis_type"], "EXPLORATORY")


if __name__ == "__main__":
    unittest.main()
