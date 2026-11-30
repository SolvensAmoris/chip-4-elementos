import unittest

from chip4_elements.epistemic_contract.states import (
    AuthorizationStatus,
    ExperimentalOutcome,
    StateTransitionError,
    ValidationStatus,
    may_publish,
    transition_authorization,
)
from chip4_elements.epistemic_contract.validator import validate_record


def record():
    return {
        "claim": {
            "id": "C-003",
            "statement": "El orden de operadores cambia el estado final.",
            "scope": {
                "system": "CHIP-4-elementos",
                "experiment": "EXP-003",
                "conditions": {"alpha": 0.1, "fraction": 0.1, "boundary": "fixed-zero"},
            },
        },
        "hypothesis": {
            "expected_result": "X y Y difieren para la entrada asimétrica.",
            "conditions": {"input": "asymmetric-5x5"},
        },
        "invariant": {
            "property": "No aplica: se evalúa diferencia entre operadores.",
            "applicable": False,
            "measurement_method": "No aplica",
        },
        "metric": {
            "name": "L1",
            "definition": "Suma de diferencias absolutas elemento a elemento.",
            "units": "unidades de campo",
        },
        "tolerance": {
            "value": "L1 > 0",
            "justification": "Criterio ilustrativo fijado antes de ejecutar.",
            "established_before_execution": True,
        },
        "outcome": {"value": "NOT_EVALUATED", "rationale": "Pendiente de ejecución."},
        "evidence": {
            "data": [],
            "code_revision": "abc123",
            "parameters": {"alpha": 0.1, "fraction": 0.1},
            "hashes": {},
            "execution_record": "pending",
        },
        "authorization": {
            "criterion": "Revisión posterior del registro.",
            "authorized_by": "pending",
            "accepted_scope": {
                "system": "CHIP-4-elementos",
                "experiment": "EXP-003",
                "conditions": {"alpha": 0.1, "fraction": 0.1, "boundary": "fixed-zero"},
            },
        },
    }


class EpistemicContractTests(unittest.TestCase):
    def test_valid_record_with_same_scope(self):
        self.assertEqual(validate_record(record()).status, ValidationStatus.VALID)

    def test_scope_expansion_is_invalid(self):
        item = record()
        item["authorization"]["accepted_scope"]["conditions"]["alpha"] = [0.0, 0.25]
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_omitting_tested_conditions_is_invalid(self):
        item = record()
        item["authorization"]["accepted_scope"]["conditions"] = {}
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_post_execution_tolerance_is_invalid(self):
        item = record()
        item["tolerance"]["established_before_execution"] = False
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_missing_required_field_is_incomplete(self):
        item = record()
        del item["evidence"]["hashes"]
        self.assertEqual(validate_record(item).status, ValidationStatus.INCOMPLETE)

    def test_failed_is_not_invalid(self):
        item = record()
        item["outcome"] = {"value": "FAILED", "rationale": "No cumplió el criterio."}
        self.assertEqual(validate_record(item).status, ValidationStatus.VALID)

    def test_invalid_record_cannot_be_authorized(self):
        with self.assertRaises(StateTransitionError):
            transition_authorization(
                AuthorizationStatus.NOT_REQUESTED,
                AuthorizationStatus.AUTHORIZED,
                ValidationStatus.INVALID,
                ExperimentalOutcome.SUPPORTED,
            )

    def test_supported_pending_cannot_be_published(self):
        self.assertFalse(may_publish(ValidationStatus.PENDING, AuthorizationStatus.NOT_REQUESTED))

    def test_valid_failed_can_be_authorized_as_a_record(self):
        self.assertEqual(
            transition_authorization(
                AuthorizationStatus.NOT_REQUESTED,
                AuthorizationStatus.AUTHORIZED,
                ValidationStatus.VALID,
                ExperimentalOutcome.FAILED,
            ),
            AuthorizationStatus.AUTHORIZED,
        )


if __name__ == "__main__":
    unittest.main()
