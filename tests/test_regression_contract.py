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


def _rehash(item):
    item["protocol"]["protocol_hash"] = compute_protocol_hash(item)
    item["evidence"]["protocol_hash"] = item["protocol"]["protocol_hash"]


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

    def test_claim_range_contains_single_executed_value(self):
        item = valid_record()
        item["claim"]["scope"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": True,
        }
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.VALID)

    def test_execution_outside_claim_range_is_invalid(self):
        item = valid_record()
        item["claim"]["scope"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": True,
        }
        item["evidence"]["execution_conditions"]["conditions"]["alpha"] = 0.31
        _rehash(item)
        report = validate_record(item)
        self.assertEqual(report.status, ValidationStatus.INVALID)
        self.assertTrue(any("claim" in issue for issue in report.issues))

    def test_exclusive_range_endpoint_is_rejected(self):
        item = valid_record()
        item["claim"]["scope"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": False,
        }
        item["evidence"]["execution_conditions"]["conditions"]["alpha"] = 0.3
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_set_scope_contains_member_and_rejects_nonmember(self):
        item = valid_record()
        item["claim"]["scope"]["conditions"]["boundary"] = {
            "kind": "set", "values": ["fixed-zero", "reflective"],
        }
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.VALID)
        item["evidence"]["execution_conditions"]["conditions"]["boundary"] = "periodic"
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_authorized_scope_must_be_subset_of_executed_scope(self):
        item = valid_record()
        item["claim"]["scope"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": True,
        }
        item["evidence"]["execution_conditions"]["conditions"] = [
            {"alpha": 0.1, "fraction": 0.1, "boundary": "fixed-zero"},
            {"alpha": 0.2, "fraction": 0.1, "boundary": "fixed-zero"},
            {"alpha": 0.3, "fraction": 0.1, "boundary": "fixed-zero"},
        ]
        item["authorization"]["accepted_scope"]["conditions"] = [
            {"alpha": 0.1, "fraction": 0.1, "boundary": "fixed-zero"},
            {"alpha": 0.2, "fraction": 0.1, "boundary": "fixed-zero"},
        ]
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.VALID)
        item["authorization"]["accepted_scope"]["conditions"].append(
            {"alpha": 0.4, "fraction": 0.1, "boundary": "fixed-zero"}
        )
        _rehash(item)
        report = validate_record(item)
        self.assertEqual(report.status, ValidationStatus.INVALID)
        self.assertTrue(any("autorizado" in issue for issue in report.issues))

    def test_execution_range_cannot_claim_unverified_coverage(self):
        item = valid_record()
        item["evidence"]["execution_conditions"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": True,
        }
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_point_sets_do_not_invent_untested_cross_combinations(self):
        item = valid_record()
        item["claim"]["scope"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": True,
        }
        item["claim"]["scope"]["conditions"]["temperature"] = {
            "kind": "range", "min": 18, "max": 25,
            "min_inclusive": True, "max_inclusive": True,
        }
        item["evidence"]["execution_conditions"]["conditions"] = [
            {"alpha": 0.1, "temperature": 18, "fraction": 0.1, "boundary": "fixed-zero"},
            {"alpha": 0.3, "temperature": 25, "fraction": 0.1, "boundary": "fixed-zero"},
        ]
        item["authorization"]["accepted_scope"]["conditions"] = [
            {"alpha": 0.1, "temperature": 25, "fraction": 0.1, "boundary": "fixed-zero"},
        ]
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)
        item["authorization"]["accepted_scope"]["conditions"] = [
            {"alpha": 0.1, "temperature": 18, "fraction": 0.1, "boundary": "fixed-zero"},
        ]
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.VALID)

    def test_missing_condition_dimension_is_not_unrestricted(self):
        item = valid_record()
        del item["evidence"]["execution_conditions"]["conditions"]["fraction"]
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_empty_conditions_are_incomplete_not_unrestricted(self):
        item = valid_record()
        item["claim"]["scope"]["conditions"] = {}
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.INCOMPLETE)

    def test_unknown_scope_fields_are_invalid(self):
        item = valid_record()
        item["claim"]["scope"]["unrecognized"] = "ignored?"
        _rehash(item)
        self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

    def test_malformed_or_unknown_condition_descriptors_are_invalid(self):
        malformed = (
            {"kind": "range", "min": 0.1, "max": 0.3},
            {"kind": "unknown", "values": [1]},
            {"kind": "set", "values": ["A", "A"]},
        )
        for descriptor in malformed:
            with self.subTest(descriptor=descriptor):
                item = valid_record()
                item["claim"]["scope"]["conditions"]["alpha"] = descriptor
                _rehash(item)
                self.assertEqual(validate_record(item).status, ValidationStatus.INVALID)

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


class BaseMutationPairTests(unittest.TestCase):
    """Cada mutación parte de un registro que primero debe ser VALID."""

    def assert_valid_base(self, item):
        report = validate_record(item)
        self.assertEqual(
            report.status, ValidationStatus.VALID,
            f"El fixture base no es válido: {report.issues}",
        )

    def assert_invalid_for(self, item, fragment):
        report = validate_record(item)
        self.assertEqual(report.status, ValidationStatus.INVALID, report.issues)
        self.assertTrue(
            any(fragment in issue.lower() for issue in report.issues),
            f"Rechazo por motivo distinto de {fragment!r}: {report.issues}",
        )

    def test_synthetic_base_record_is_valid(self):
        self.assert_valid_base(valid_record())

    def test_pair_authorization_expansion_is_rejected_for_scope(self):
        base = valid_record()
        self.assert_valid_base(base)

        mutated = deepcopy(base)
        # Única mutación semántica: aceptar alpha=0.2, no ejecutado.
        mutated["authorization"]["accepted_scope"]["conditions"]["alpha"] = 0.2

        self.assert_invalid_for(mutated, "autorizado")

    def test_pair_claim_narrowing_excludes_the_executed_point(self):
        base = valid_record()
        base["claim"]["scope"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": True,
        }
        _rehash(base)
        self.assert_valid_base(base)

        mutated = deepcopy(base)
        # Única mutación semántica: el claim pasa de rango a valor exacto.
        mutated["claim"]["scope"]["conditions"]["alpha"] = 0.05
        _rehash(mutated)

        self.assert_invalid_for(mutated, "claim")

    def test_pair_untested_cross_combination_is_rejected(self):
        base = valid_record()
        base["claim"]["scope"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": True,
        }
        base["claim"]["scope"]["conditions"]["temperature"] = {
            "kind": "range", "min": 18, "max": 25,
            "min_inclusive": True, "max_inclusive": True,
        }
        base["evidence"]["execution_conditions"]["conditions"] = [
            {"alpha": 0.1, "temperature": 18, "fraction": 0.1, "boundary": "fixed-zero"},
            {"alpha": 0.3, "temperature": 25, "fraction": 0.1, "boundary": "fixed-zero"},
        ]
        base["authorization"]["accepted_scope"]["conditions"] = [
            {"alpha": 0.1, "temperature": 18, "fraction": 0.1, "boundary": "fixed-zero"},
        ]
        _rehash(base)
        self.assert_valid_base(base)

        mutated = deepcopy(base)
        # Solo cambia el punto solicitado para autorización. Esa combinación
        # está dentro del claim, pero no aparece entre los puntos ejecutados.
        mutated["authorization"]["accepted_scope"]["conditions"] = [
            {"alpha": 0.1, "temperature": 25, "fraction": 0.1, "boundary": "fixed-zero"},
        ]
        _rehash(mutated)

        self.assert_invalid_for(mutated, "autorizado")

    def test_pair_malformed_analysis_type_returns_invalid_without_exception(self):
        base = valid_record()
        self.assert_valid_base(base)

        mutated = deepcopy(base)
        mutated["protocol"]["analysis_type"] = []

        report = validate_record(mutated)
        self.assertEqual(report.status, ValidationStatus.INVALID)
        self.assertTrue(any("analysis_type" in issue for issue in report.issues))

    def test_pair_missing_required_field_returns_incomplete(self):
        base = valid_record()
        self.assert_valid_base(base)

        mutated = deepcopy(base)
        del mutated["evidence"]["execution_record"]

        report = validate_record(mutated)
        self.assertEqual(report.status, ValidationStatus.INCOMPLETE)

    def test_pair_protocol_hash_tampering_is_rejected_as_integrity_failure(self):
        base = valid_record()
        self.assert_valid_base(base)

        mutated = deepcopy(base)
        # Solo se altera el hash declarado; no se recalcula.
        mutated["protocol"]["protocol_hash"] = "0" * 64

        self.assert_invalid_for(mutated, "huella")

    def test_scope_regression_test_kills_disabled_scope_guard(self):
        base = valid_record()
        base["claim"]["scope"]["conditions"]["alpha"] = {
            "kind": "range", "min": 0.1, "max": 0.3,
            "min_inclusive": True, "max_inclusive": True,
        }
        _rehash(base)
        self.assert_valid_base(base)

        mutated = deepcopy(base)
        mutated["claim"]["scope"]["conditions"]["alpha"] = 0.05
        _rehash(mutated)
        self.assert_invalid_for(mutated, "claim")

        # Mutante controlado: simula eliminar la regla E ⊆ C.
        with patch(
            "chip4_elements.epistemic_contract.validator.scope_contains",
            return_value=True,
        ):
            mutant_report = validate_record(mutated)
        self.assertEqual(
            mutant_report.status, ValidationStatus.VALID,
            "La prueba no depende de la regla de inclusión del claim.",
        )

    def test_authorization_regression_test_kills_disabled_authorization_guard(self):
        base = valid_record()
        self.assert_valid_base(base)

        mutated = deepcopy(base)
        mutated["authorization"]["accepted_scope"]["conditions"]["alpha"] = 0.2
        self.assert_invalid_for(mutated, "autorizado")

        # Mutante controlado: simula eliminar la regla A ⊆ E.
        with patch(
            "chip4_elements.epistemic_contract.validator.execution_contains_authorization",
            return_value=True,
        ):
            mutant_report = validate_record(mutated)
        self.assertEqual(
            mutant_report.status, ValidationStatus.VALID,
            "La prueba no depende de la regla de contención de autorización.",
        )
