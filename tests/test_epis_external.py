import copy
import unittest

from chip4_elements.starkcore_epis.external import (
    ExternalEnvelopeError,
    import_external_envelope,
    verify_external_envelope,
)
from chip4_elements.starkcore_epis.ledger import EventLedger


def valid_envelope():
    digest = "a" * 64
    return {
        "schema": "starkcore-epis-evidence-envelope-v1",
        "source": {
            "repository": "SolvensAmoris/criptocromo",
            "experiment": "ATANOR-AT004-001",
            "campaign_protocol": "ATANOR-AT004-001-AMENDMENT-01-v1.0.0",
            "run_id": "b" * 64,
            "source_revision": "c" * 40,
        },
        "subject": {"seed": 42, "K": 0.5, "config": {"N": 24, "dt": 0.1}},
        "integrity": {
            "status": "INTEGRITY_VERIFIED",
            "manifest_sha256": digest,
            "results_sha256": digest,
            "input_sha256": {
                "model_source_sha256": digest,
                "dependency_lock_sha256": digest,
                "campaign_source_sha256": digest,
                "protocol_sha256": digest,
            },
        },
        "epistemic_boundary": {
            "validation_status": "NOT_EVALUATED",
            "authorization_status": "NOT_AUTHORIZED",
            "execution_attestation": "NOT_INDEPENDENTLY_ATTESTED",
            "scientific_claim_status": "NOT_EVALUATED",
            "limitations": ["Hashes do not establish scientific truth."],
        },
    }


class ExternalEnvelopeTests(unittest.TestCase):
    def test_valid_envelope_is_only_structurally_verified(self):
        receipt = verify_external_envelope(valid_envelope())
        self.assertEqual(receipt["status"], "ENVELOPE_STRUCTURE_VERIFIED")
        self.assertEqual(receipt["authentication_status"], "NOT_AUTHENTICATED")
        self.assertEqual(receipt["validation_status"], "NOT_EVALUATED")
        self.assertEqual(receipt["authorization_status"], "NOT_AUTHORIZED")

    def test_import_appends_external_evidence_without_authorizing(self):
        ledger = EventLedger()
        event = import_external_envelope(valid_envelope(), ledger)
        self.assertEqual(event["kind"], "EXTERNAL_EVIDENCE_IMPORTED")
        self.assertEqual(event["role"], "EXTERNAL_EVIDENCE_IMPORTER")
        self.assertEqual(event["payload"]["trust_boundary"]["authorization_status"], "NOT_AUTHORIZED")
        self.assertTrue(EventLedger.verify(ledger.events))

    def test_rejects_unauthorized_boundary_upgrade(self):
        envelope = valid_envelope()
        envelope["epistemic_boundary"]["authorization_status"] = "AUTHORIZED"
        with self.assertRaisesRegex(ExternalEnvelopeError, "authorization_status"):
            verify_external_envelope(envelope)

    def test_rejects_validation_upgrade(self):
        envelope = valid_envelope()
        envelope["epistemic_boundary"]["validation_status"] = "VALID"
        with self.assertRaisesRegex(ExternalEnvelopeError, "validation_status"):
            verify_external_envelope(envelope)

    def test_rejects_invalid_source_digest(self):
        envelope = valid_envelope()
        envelope["integrity"]["results_sha256"] = "not-a-digest"
        with self.assertRaisesRegex(ExternalEnvelopeError, "results_sha256"):
            verify_external_envelope(envelope)

    def test_rejects_missing_input_digest(self):
        envelope = valid_envelope()
        del envelope["integrity"]["input_sha256"]["protocol_sha256"]
        with self.assertRaisesRegex(ExternalEnvelopeError, "exactly the four"):
            verify_external_envelope(envelope)

    def test_rejects_unknown_schema(self):
        envelope = valid_envelope()
        envelope["schema"] = "future-schema"
        with self.assertRaisesRegex(ExternalEnvelopeError, "unsupported envelope schema"):
            verify_external_envelope(envelope)

    def test_receipt_changes_when_envelope_changes(self):
        envelope = valid_envelope()
        first = verify_external_envelope(envelope)["envelope_sha256"]
        changed = copy.deepcopy(envelope)
        changed["subject"]["seed"] = 43
        second = verify_external_envelope(changed)["envelope_sha256"]
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
