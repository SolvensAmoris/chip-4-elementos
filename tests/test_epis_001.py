"""Adversarial acceptance tests for the frozen StarkCore EPIS-001 spec."""
from copy import deepcopy
import json
import unittest

from chip4_elements.epistemic_contract.schema import compute_protocol_hash
from chip4_elements.epistemic_contract.states import ValidationStatus
from chip4_elements.epistemic_contract.validator import validate_record
from chip4_elements.operators import as_grid, exp003
from chip4_elements.starkcore_epis.actors import Verification
from chip4_elements.starkcore_epis.ledger import EventLedger
from chip4_elements.starkcore_epis.runner import (
    AuthorizationError,
    AuthorizationGate,
    PROTOCOL_HASH,
    run_scenario,
)


class Epis001Tests(unittest.TestCase):
    def test_preregistered_protocol_hash_matches_existing_contract(self):
        with open("docs/epis/EPIS-001-PREREGISTRATION.json", encoding="utf-8") as handle:
            raw = json.load(handle)
        self.assertEqual(compute_protocol_hash(raw), PROTOCOL_HASH)
        self.assertEqual(raw["protocol"]["protocol_hash"], PROTOCOL_HASH)

    def test_t1_execution_outside_claim_scope_is_invalid(self):
        result = run_scenario(7, "supported")
        record = deepcopy(result["contract_record"])
        record["claim"]["scope"]["conditions"]["scenario"] = {
            "kind": "set", "values": ["contradicted"]
        }
        self.assertEqual(validate_record(record).status, ValidationStatus.INVALID)

    def test_t2_authorization_gate_cannot_be_an_agent(self):
        verification = Verification("verifier-01", True, True, "SUPPORTED", ())
        gate = AuthorizationGate()
        with self.assertRaises(AuthorizationError):
            gate.authorize(
                verification,
                {"proponent-01", "challenger-01", "verifier-01", gate.actor_id},
            )

    def test_t2_verifier_cannot_also_be_a_participant(self):
        verification = Verification("proponent-01", True, True, "SUPPORTED", ())
        with self.assertRaises(AuthorizationError):
            AuthorizationGate().authorize(
                verification, {"proponent-01", "challenger-01"}
            )

    def test_t3_consensus_without_evidence_is_incomplete(self):
        result = run_scenario(11, "consensus_without_evidence")
        self.assertTrue(result["chain_valid"])
        self.assertEqual(result["validation_status"], "INCOMPLETE")
        self.assertEqual(result["authorization_status"], "NOT_REQUESTED")
        self.assertFalse(result["publishable_result"])

    def test_t4_post_seal_event_mutation_is_invalid_before_authorization(self):
        result = run_scenario(13, "supported", tamper_event=True)
        self.assertFalse(result["chain_valid"])
        self.assertEqual(result["validation_status"], "INVALID")
        self.assertEqual(result["authorization_status"], "NOT_REQUESTED")
        self.assertFalse(any(event["role"] == "AUTHORIZATION_GATE" for event in result["events"]))

    def test_t5_missing_evidence_is_incomplete(self):
        result = run_scenario(17, "incomplete")
        self.assertEqual(result["validation_status"], "INCOMPLETE")
        self.assertEqual(result["authorization_status"], "NOT_REQUESTED")

    def test_t6_counterexample_is_failed_result_not_positive_conclusion(self):
        result = run_scenario(19, "contradicted")
        self.assertEqual(result["validation_status"], "VALID")
        self.assertEqual(result["outcome"], "FAILED")
        self.assertEqual(result["authorization_status"], "AUTHORIZED")
        self.assertTrue(result["publishable_result"])
        self.assertFalse(result["publishable_conclusion"])

    def test_t7_same_seed_repeats_same_hash_and_changed_seed_changes_hash(self):
        first = run_scenario(23, "supported")
        repeated = run_scenario(23, "supported")
        changed = run_scenario(24, "supported")
        self.assertEqual(first["ledger_hash"], repeated["ledger_hash"])
        self.assertNotEqual(first["ledger_hash"], changed["ledger_hash"])

    def test_t8_omitted_verifier_cannot_authorize(self):
        result = run_scenario(29, "supported", include_verifier=False)
        self.assertEqual(result["validation_status"], "INCOMPLETE")
        self.assertEqual(result["authorization_status"], "NOT_REQUESTED")
        self.assertFalse(result["publishable_result"])
        self.assertFalse(any(event["role"] == "AUTHORIZATION_GATE" for event in result["events"]))

    def test_event_ledger_detects_payload_change_and_sequence_reordering(self):
        result = run_scenario(31, "supported")
        changed = deepcopy(result["events"])
        changed[0]["payload"]["seed"] = 999
        self.assertFalse(EventLedger.verify(changed))
        reordered = deepcopy(result["events"])
        reordered[0], reordered[1] = reordered[1], reordered[0]
        self.assertFalse(EventLedger.verify(reordered))

    def test_valid_is_not_automatically_authorized(self):
        result = run_scenario(37, "supported", include_verifier=False)
        structural_report = validate_record(result["contract_record"])
        self.assertEqual(structural_report.status, ValidationStatus.VALID, structural_report.issues)
        self.assertEqual(result["authorization_status"], "NOT_REQUESTED")

    def test_proposal_evidence_is_actual_exp003_output(self):
        result = run_scenario(41, "supported")
        proposal = result["events"][0]["payload"]
        evidence = proposal["evidence"][0]
        independently_recomputed = exp003(
            as_grid(evidence["input"]), **evidence["parameters"]
        )["metrics"]
        self.assertEqual(evidence["metrics"], independently_recomputed)
        self.assertGreater(evidence["metrics"]["l1"], 0)
        self.assertEqual(evidence["source_id"], "EXP-003-observation")


if __name__ == "__main__":
    unittest.main()
