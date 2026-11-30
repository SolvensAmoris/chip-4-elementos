import copy
import unittest

from chip4_elements.epistemic_contract.schema import compute_protocol_hash
from chip4_elements.epistemic_contract.states import (
    AuthorizationStatus,
    ExperimentalOutcome,
    StateTransitionError,
    ValidationStatus,
    may_publish_conclusion,
    may_publish_result,
    transition_authorization,
)
from chip4_elements.epistemic_contract.validator import validate_record


def record():
    item = {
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
        "protocol": {
            "version": "1.0.0",
            "preregistered_at": "2026-11-29T10:00:00-08:00",
            "protocol_hash": "",
            "analysis_type": "CONFIRMATORY",
        },
        "outcome": {"value": "NOT_EVALUATED", "rationale": "Pendiente de ejecución."},
        "evidence": {
            "data": [],
            "code_revision": "abc123",
            "parameters": {"alpha": 0.1, "fraction": 0.1},
            "hashes": {},
            "execution_record": "run-003",
            "execution_conditions": {
                "system": "CHIP-4-elementos",
                "experiment": "EXP-003",
                "conditions": {"alpha": 0.1, "fraction": 0.1, "boundary": "fixed-zero"},
            },
            "protocol_hash": "",
            "executed_at": "2026-11-29T10:05:00-08:00",
            "deviations": [],
        },
        "authorization": {
            "criterion": "Revisión posterior del registro.",
            "authorized_by": "reviewer-1",
            "accepted_scope": {
                "system": "CHIP-4-elementos",
                "experiment": "EXP-003",
                "conditions": {"alpha": 0.1, "fraction": 0.1, "boundary": "fixed-zero"},
            },
        },
    }
    item["protocol"]["protocol_hash"] = compute_protocol_hash(item)
    item["evidence"]["protocol_hash"] = item["protocol"]["protocol_hash"]
    return item


class EpistemicContractTests(unittest.TestCase):
    def test_valid_preregistered_record(self):
        self.assertEqual(validate_record(record()).status, ValidationStatus.VALID)

    def test_accepted_scope_is_checked_against_execution(self):
        item = record()
        item["authorization"]["accepted_scope"]["conditions"]["alpha"] = 0.2
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_claim_scope_does_not_substitute_for_execution_scope(self):
        item = record()
        item["claim"]["scope"]["conditions"]["alpha"] = 0.1
        item["evidence"]["execution_conditions"]["conditions"]["alpha"] = 0.2
        item["authorization"]["accepted_scope"]["conditions"]["alpha"] = 0.1
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_missing_section_is_incomplete(self):
        item = record()
        del item["tolerance"]
        self.assertEqual(validate_record(item).status, ValidationStatus.INCOMPLETE)

    def test_missing_field_is_incomplete(self):
        item = record()
        del item["evidence"]["execution_conditions"]
        self.assertEqual(validate_record(item).status, ValidationStatus.INCOMPLETE)

    def test_none_tolerance_value_is_invalid(self):
        item = record()
        item["tolerance"]["value"] = None
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_tolerance_not_preregistered_is_invalid(self):
        item = record()
        item["tolerance"]["established_before_execution"] = False
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_protocol_tampering_is_detected(self):
        item = record()
        item["hypothesis"]["expected_result"] = "Cambió después del prerregistro."
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_execution_must_reference_preregistered_hash(self):
        item = record()
        item["evidence"]["protocol_hash"] = "0" * 64
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_execution_before_preregistration_is_invalid(self):
        item = record()
        item["evidence"]["executed_at"] = "2026-11-29T09:00:00-08:00"
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_deviation_requires_exploratory_classification(self):
        item = record()
        item["evidence"]["deviations"] = ["Se modificó el filtro después de ejecutar."]
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_documented_deviation_can_be_exploratory(self):
        item = record()
        item["evidence"]["deviations"] = ["Se modificó el filtro después de ejecutar."]
        item["protocol"]["analysis_type"] = "EXPLORATORY"
        item["protocol"]["protocol_hash"] = compute_protocol_hash(item)
        item["evidence"]["protocol_hash"] = item["protocol"]["protocol_hash"]
        self.assertEqual(validate_record(item).status, ValidationStatus.VALID)

    def test_failed_can_be_published_as_result(self):
        self.assertTrue(may_publish_result(ValidationStatus.VALID, ExperimentalOutcome.FAILED, AuthorizationStatus.AUTHORIZED))

    def test_failed_cannot_be_published_as_positive_conclusion(self):
        self.assertFalse(may_publish_conclusion(
            ValidationStatus.VALID, ExperimentalOutcome.FAILED, AuthorizationStatus.AUTHORIZED
        ))

    def test_supported_can_be_published_as_conclusion(self):
        self.assertTrue(may_publish_conclusion(
            ValidationStatus.VALID, ExperimentalOutcome.SUPPORTED, AuthorizationStatus.AUTHORIZED
        ))

    def test_not_evaluated_cannot_be_published_as_result(self):
        self.assertFalse(may_publish_result(
            ValidationStatus.VALID, ExperimentalOutcome.NOT_EVALUATED,
            AuthorizationStatus.AUTHORIZED
        ))

    def test_invalid_record_cannot_be_authorized(self):
        with self.assertRaises(StateTransitionError):
            transition_authorization(
                AuthorizationStatus.NOT_REQUESTED,
                AuthorizationStatus.AUTHORIZED,
                ValidationStatus.INVALID,
                ExperimentalOutcome.SUPPORTED,
            )

    def test_valid_failed_can_be_authorized_as_result(self):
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
