"""Import and structurally verify external EPIS evidence envelopes.

This receiver checks schema, digest syntax and declared epistemic boundaries.
It cannot re-hash source files absent the original run bundle, authenticate the
producer, attest execution, validate scientific claims, or authorize anything.
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import Any

from .ledger import EventLedger, canonical_bytes

ENVELOPE_SCHEMA = "starkcore-epis-evidence-envelope-v1"
EXPECTED_INPUT_DIGESTS = {
    "model_source_sha256",
    "dependency_lock_sha256",
    "campaign_source_sha256",
    "protocol_sha256",
}


class ExternalEnvelopeError(ValueError):
    """Raised when an external evidence envelope violates its contract."""


def _require_digest(value: Any, label: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ExternalEnvelopeError(f"{label} must be a lowercase SHA-256 digest")
    return value


def verify_external_envelope(envelope: dict) -> dict:
    """Check the external envelope's structure without upgrading its trust state."""
    if not isinstance(envelope, dict):
        raise ExternalEnvelopeError("envelope must be an object")
    if set(envelope) != {"schema", "source", "subject", "integrity", "epistemic_boundary"}:
        raise ExternalEnvelopeError("envelope has missing or unexpected top-level fields")
    if envelope.get("schema") != ENVELOPE_SCHEMA:
        raise ExternalEnvelopeError(f"unsupported envelope schema: {envelope.get('schema')}")

    source = envelope.get("source")
    subject = envelope.get("subject")
    integrity = envelope.get("integrity")
    boundary = envelope.get("epistemic_boundary")
    if not all(isinstance(value, dict) for value in (source, subject, integrity, boundary)):
        raise ExternalEnvelopeError("source, subject, integrity and epistemic_boundary must be objects")

    if source.get("repository") != "SolvensAmoris/criptocromo":
        raise ExternalEnvelopeError("unexpected source repository")
    if source.get("experiment") != "ATANOR-AT004-001":
        raise ExternalEnvelopeError("unexpected source experiment")
    for field in ("run_id",):
        _require_digest(source.get(field), f"source.{field}")
    revision = source.get("source_revision")
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ExternalEnvelopeError("source_revision must be a full lowercase Git SHA")
    protocol = source.get("campaign_protocol")
    if not isinstance(protocol, str) or not protocol.strip():
        raise ExternalEnvelopeError("campaign_protocol must be a non-empty string")

    seed = subject.get("seed")
    coupling_k = subject.get("K")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ExternalEnvelopeError("subject.seed must be a non-negative integer")
    if isinstance(coupling_k, bool) or not isinstance(coupling_k, (int, float)) or not math.isfinite(coupling_k):
        raise ExternalEnvelopeError("subject.K must be finite and numeric")
    if not isinstance(subject.get("config"), dict):
        raise ExternalEnvelopeError("subject.config must be an object")

    if integrity.get("status") != "INTEGRITY_VERIFIED":
        raise ExternalEnvelopeError("source adapter did not declare INTEGRITY_VERIFIED")
    _require_digest(integrity.get("manifest_sha256"), "integrity.manifest_sha256")
    _require_digest(integrity.get("results_sha256"), "integrity.results_sha256")
    input_hashes = integrity.get("input_sha256")
    if not isinstance(input_hashes, dict) or set(input_hashes) != EXPECTED_INPUT_DIGESTS:
        raise ExternalEnvelopeError("input_sha256 must contain exactly the four registered source digests")
    for key, value in input_hashes.items():
        _require_digest(value, f"integrity.input_sha256.{key}")

    required_boundary = {
        "validation_status": "NOT_EVALUATED",
        "authorization_status": "NOT_AUTHORIZED",
        "execution_attestation": "NOT_INDEPENDENTLY_ATTESTED",
        "scientific_claim_status": "NOT_EVALUATED",
    }
    for key, expected in required_boundary.items():
        if boundary.get(key) != expected:
            raise ExternalEnvelopeError(f"epistemic boundary violation: {key} must remain {expected}")
    limitations = boundary.get("limitations")
    if not isinstance(limitations, list) or not limitations or not all(
        isinstance(item, str) and item.strip() for item in limitations
    ):
        raise ExternalEnvelopeError("epistemic_boundary.limitations must be a non-empty string list")

    try:
        envelope_digest = hashlib.sha256(canonical_bytes(envelope)).hexdigest()
    except (TypeError, ValueError) as exc:
        raise ExternalEnvelopeError(f"envelope is not canonical-JSON serializable: {exc}") from exc

    return {
        "status": "ENVELOPE_STRUCTURE_VERIFIED",
        "envelope_sha256": envelope_digest,
        "source_repository": source["repository"],
        "source_experiment": source["experiment"],
        "run_id": source["run_id"],
        "source_revision": revision,
        "validation_status": "NOT_EVALUATED",
        "authorization_status": "NOT_AUTHORIZED",
        "execution_attestation": "NOT_INDEPENDENTLY_ATTESTED",
        "authentication_status": "NOT_AUTHENTICATED",
    }


def verify_epistemic_authorization_policy(events) -> bool:
    """Fail closed: the current receiver supports imports, never authorization grants.

    Hash-chain integrity is intentionally checked by EventLedger.verify separately.
    This policy check does not authenticate actor_id or role strings.
    """
    for index, event in enumerate(events):
        if not isinstance(event, dict) or event.get("kind") != "EXTERNAL_EVIDENCE_IMPORTED":
            raise ExternalEnvelopeError(
                f"event {index}: unsupported event kind; authorization grants are not implemented"
            )
        payload = event.get("payload")
        if not isinstance(payload, dict):
            raise ExternalEnvelopeError(f"event {index}: payload must be an object")
        verify_external_envelope(payload.get("envelope"))
        for location in ("receipt", "trust_boundary"):
            record = payload.get(location)
            if not isinstance(record, dict):
                raise ExternalEnvelopeError(f"event {index}: {location} missing")
            expected = {
                "authentication_status": "NOT_AUTHENTICATED",
                "validation_status": "NOT_EVALUATED",
                "authorization_status": "NOT_AUTHORIZED",
            }
            for key, value in expected.items():
                if record.get(key) != value:
                    raise ExternalEnvelopeError(
                        f"event {index}: {location}.{key} must remain {value}"
                    )
    return True


def import_external_envelope(
    envelope: dict,
    ledger: EventLedger,
    *,
    actor_id: str = "epis-importer-01",
) -> dict:
    """Append a verified-shape envelope to the local ledger as external evidence."""
    if not isinstance(ledger, EventLedger):
        raise TypeError("ledger must be an EventLedger")
    if not isinstance(actor_id, str) or not actor_id.strip():
        raise ValueError("actor_id must be a non-empty string")
    receipt = verify_external_envelope(envelope)
    return ledger.append(
        actor_id=actor_id,
        role="EXTERNAL_EVIDENCE_IMPORTER",
        kind="EXTERNAL_EVIDENCE_IMPORTED",
        payload={
            "receipt": receipt,
            "envelope": envelope,
            "trust_boundary": {
                "authentication_status": "NOT_AUTHENTICATED",
                "validation_status": "NOT_EVALUATED",
                "authorization_status": "NOT_AUTHORIZED",
            },
        },
    )
