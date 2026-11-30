"""Ensayo sintético E2E aislado: validez base y mutación A ⊄ E."""
from copy import deepcopy
import unittest
from unittest.mock import patch

from test_regression_contract import valid_record
from chip4_elements.epistemic_contract.states import (
    AuthorizationStatus,
    ExperimentalOutcome,
    ValidationStatus,
    may_publish_conclusion,
    may_publish_result,
)
from chip4_elements.epistemic_contract.validator import validate_record


class SyntheticAuthorizationScopeE2ETests(unittest.TestCase):
    def test_valid_execution_then_single_authorization_scope_breach(self):
        # Base: fixture real ya usado por la suite integrada.
        base = valid_record()
        base["outcome"]["value"] = ExperimentalOutcome.SUPPORTED.value
        base["outcome"]["rationale"] = (
            "Resultado sintético SUPPORTED para probar el flujo del contrato."
        )

        base_report = validate_record(base)
        self.assertEqual(base_report.status, ValidationStatus.VALID, base_report.issues)
        self.assertTrue(may_publish_result(
            base_report.status, ExperimentalOutcome.SUPPORTED,
            AuthorizationStatus.AUTHORIZED,
        ))
        self.assertTrue(may_publish_conclusion(
            base_report.status, ExperimentalOutcome.SUPPORTED,
            AuthorizationStatus.AUTHORIZED,
        ))

        # Una sola mutación: autorización pide alpha=0.2; ejecución probó 0.1.
        mutated = deepcopy(base)
        mutated["authorization"]["accepted_scope"]["conditions"]["alpha"] = 0.2

        report = validate_record(mutated)
        self.assertEqual(report.status, ValidationStatus.INVALID, report.issues)
        self.assertEqual(
            report.issues,
            ("el alcance autorizado incluye condiciones que no fueron ejecutadas",),
        )

        # Mutante controlado: al retirar A ⊆ E, el mismo registro pasa.
        with patch(
            "chip4_elements.epistemic_contract.validator.execution_contains_authorization",
            return_value=True,
        ):
            mutant_report = validate_record(mutated)

        self.assertEqual(mutant_report.status, ValidationStatus.VALID, mutant_report.issues)


if __name__ == "__main__":
    unittest.main()
