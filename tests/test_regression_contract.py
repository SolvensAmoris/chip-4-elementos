"""Regresiones para defectos observados en el contrato epistemológico.

Estas pruebas se escriben contra la API real de main:
validate_record() -> ValidationReport(status, issues).
"""
from copy import deepcopy
import unittest
from unittest.mock import patch

from chip4_elements.epistemic_contract.schema import (
    IncompleteRecordError,
    compute_protocol_hash,
)
from chip4_elements.epistemic_contract.states import ValidationStatus
from chip4_elements.epistemic_contract.validator import validate_record


def valid_record():
    """Registro sintético válido conforme al esquema vigente."""
    item = {
        "claim": {
            "id": "C-REGRESSION",
            "statement": "El orden de operadores cambia el estado final.",
            "scope": {
                "system": "CHIP-4-elementos",
                "experiment": "EXP-003",
                "conditions": {
                    "alpha": 0.1,
                    "fraction": 0.1,
                    "boundary": "fixed-zero",
                },
            },
        },
        "hypothesis": {
            "expected_result": "X y Y difieren para la entrada asimétrica.",
            "conditions": {"input": "asymmetric-5x5"},
        },
        "invariant": {
            "property": "No aplica para esta comparación.",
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
            "justification": "Criterio fijado antes de ejecutar.",
            "established_before_execution": True,
        },
        "protocol": {
            "version": "1.0.0",
            "preregistered_at": "2026-11-29T10:00:00-08:00",
            "protocol_hash": "",
            "analysis_type": "CONFIRMATORY",
        },
        "outcome": {
            "value": "NOT_EVALUATED",
            "rationale": "Pendiente de ejecución.",
        },
        "evidence": {
            "data": [],
            "code_revision": "regression-test",
            "parameters": {"alpha": 0.1, "fraction": 0.1},
            "hashes": {},
            "execution_record": "run-regression",
            "execution_conditions": {
                "system": "CHIP-4-elementos",
                "experiment": "EXP-003",
                "conditions": {
                    "alpha": 0.1,
                    "fraction": 0.1,
                    "boundary": "fixed-zero",
                },
            },
            "protocol_hash": "",
            "executed_at": "2026-11-29T10:05:00-08:00",
            "deviations": [],
            "analysis_type": "CONFIRMATORY",
        },
        "authorization": {
            "criterion": "Revisión del registro.",
            "authorized_by": "reviewer-regression",
            "accepted_scope": {
                "system": "CHIP-4-elementos",
                "experiment": "EXP-003",
                "conditions": {
                    "alpha": 0.1,
                    "fraction": 0.1,
                    "boundary": "fixed-zero",
                },
            },
        },
    }
    item["protocol"]["protocol_hash"] = compute_protocol_hash(item)
    item["evidence"]["protocol_hash"] = item["protocol"]["protocol_hash"]
    return item


class EpistemicContractRegressionTests(unittest.TestCase):
    def test_claim_scope_must_match_execution_when_authorization_matches(self):
        item = valid_record()
        original_claim = deepcopy(item["claim"]["scope"])
        # Autorización y ejecución siguen coincidiendo exactamente.
        # Solo el claim queda fuera de las condiciones realmente ejecutadas.
        item["claim"]["scope"]["conditions"]["alpha"] = 0.2

        report = validate_record(item)

        self.assertEqual(report.status, ValidationStatus.INVALID)
        self.assertTrue(
            any("claim" in issue.lower() or "scope" in issue.lower()
                for issue in report.issues),
            report.issues,
        )
        self.assertEqual(original_claim["conditions"]["alpha"], 0.1)

    def test_protocol_analysis_type_with_unhashable_values_returns_report(self):
        for bad_value in ([], {}):
            with self.subTest(bad_value=bad_value):
                item = deepcopy(valid_record())
                item["protocol"]["analysis_type"] = bad_value
                try:
                    report = validate_record(item)
                except Exception as exc:  # La API debe devolver INVALID, no colapsar.
                    self.fail(
                        "validate_record lanzó una excepción no controlada: "
                        f"{type(exc).__name__}: {exc}"
                    )
                self.assertEqual(report.status, ValidationStatus.INVALID)

    def test_evidence_analysis_type_with_unhashable_values_returns_report(self):
        for bad_value in ([], {}):
            with self.subTest(bad_value=bad_value):
                item = deepcopy(valid_record())
                item["evidence"]["analysis_type"] = bad_value
                try:
                    report = validate_record(item)
                except Exception as exc:
                    self.fail(
                        "validate_record lanzó una excepción no controlada: "
                        f"{type(exc).__name__}: {exc}"
                    )
                self.assertEqual(report.status, ValidationStatus.INVALID)

    def test_outcome_value_with_unhashable_values_returns_report(self):
        for bad_value in ([], {}):
            with self.subTest(bad_value=bad_value):
                item = deepcopy(valid_record())
                item["outcome"]["value"] = bad_value
                try:
                    report = validate_record(item)
                except Exception as exc:
                    self.fail(
                        "validate_record lanzó una excepción no controlada: "
                        f"{type(exc).__name__}: {exc}"
                    )
                self.assertEqual(report.status, ValidationStatus.INVALID)

    def test_incomplete_exception_is_classified_by_type_not_message_text(self):
        # El mensaje deliberadamente no contiene "falta" ni "faltan campos".
        with patch(
            "chip4_elements.epistemic_contract.validator.ContractRecord.from_dict",
            side_effect=IncompleteRecordError("registro incompleto"),
        ):
            report = validate_record({})

        self.assertEqual(report.status, ValidationStatus.INCOMPLETE)

    def test_execution_before_declared_preregistration_is_invalid(self):
        item = deepcopy(valid_record())
        item["evidence"]["executed_at"] = "2026-11-29T09:59:00-08:00"

        report = validate_record(item)

        self.assertEqual(report.status, ValidationStatus.INVALID)
        self.assertTrue(
            any("después del prerregistro" in issue.lower()
                for issue in report.issues),
            report.issues,
        )


if __name__ == "__main__":
    unittest.main()
