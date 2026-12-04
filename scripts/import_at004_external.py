#!/usr/bin/env python3
"""Run the official EPIS receiver for the one authorized AT-004 control import."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

FROZEN_REVISION = "9d9898709d508f55f7edf778a24b88dd8c9b02d2"
CAMPAIGN_ID = "ATANOR-AT004-001"
CAMPAIGN_PROTOCOL = "ATANOR-AT004-001-AMENDMENT-01-v1.0.0"
RUN_ID = "2cb29fb75a00f2265f59d63d2ac09a19caf93554aabcd8f8fa68231dff3bc2ca"
MANIFEST_SHA256 = "c7c82ddfd26a9636d6c68a8b55bde20fea679e4b115aaab2e5fa4a920e8bfd4b"
RESULTS_SHA256 = "7eeba016c97788f7d77495b28f2e91b0db9ebe7ae62a204643ff919a4957ccde"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign-root", required=True, type=Path)
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument("--envelope", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()

    campaign = read_json(args.campaign_root / "campaign-manifest.json")
    summary_path = args.campaign_root / "summary.json"
    assert campaign.get("schema") == "AT-004-campaign-manifest-v1.0"
    assert campaign.get("campaign_id") == CAMPAIGN_ID
    assert campaign.get("protocol") == CAMPAIGN_PROTOCOL
    assert campaign.get("source_revision") == FROZEN_REVISION
    assert campaign.get("run_count") == 90
    assert RUN_ID in campaign.get("run_ids", [])
    assert sha256(summary_path) == campaign.get("summary_sha256"), "campaign summary hash mismatch"

    manifest_path = args.bundle / "manifest.json"
    results_path = args.bundle / "results.json"
    manifest = read_json(manifest_path)
    assert manifest.get("schema") == "AT-004-run-manifest-v0.2"
    assert manifest.get("source_revision") == FROZEN_REVISION
    assert manifest.get("run_id") == RUN_ID
    assert manifest.get("seed") == 0
    assert manifest.get("K") == 0.5
    assert manifest.get("config", {}).get("dt") == 0.1
    assert sha256(manifest_path) == MANIFEST_SHA256, "selected manifest hash mismatch"
    assert sha256(results_path) == RESULTS_SHA256, "selected results hash mismatch"

    # Import only the envelope freshly emitted by the official Criptocromo adapter.
    envelope = read_json(args.envelope)
    assert envelope.get("source", {}).get("run_id") == RUN_ID
    assert envelope.get("source", {}).get("source_revision") == FROZEN_REVISION
    assert envelope.get("source", {}).get("campaign_protocol") == CAMPAIGN_PROTOCOL
    assert envelope.get("subject", {}).get("seed") == 0
    assert envelope.get("subject", {}).get("K") == 0.5
    boundary = envelope.get("epistemic_boundary", {})
    assert boundary.get("validation_status") == "NOT_EVALUATED"
    assert boundary.get("authorization_status") == "NOT_AUTHORIZED"
    assert boundary.get("execution_attestation") == "NOT_INDEPENDENTLY_ATTESTED"
    assert boundary.get("scientific_claim_status") == "NOT_EVALUATED"

    from chip4_elements.starkcore_epis.external import (
        import_external_envelope,
        verify_external_envelope,
    )
    from chip4_elements.starkcore_epis.ledger import EventLedger

    receipt = verify_external_envelope(envelope)
    assert receipt["status"] == "ENVELOPE_STRUCTURE_VERIFIED"
    assert receipt["authentication_status"] == "NOT_AUTHENTICATED"
    assert receipt["validation_status"] == "NOT_EVALUATED"
    assert receipt["authorization_status"] == "NOT_AUTHORIZED"
    assert receipt["execution_attestation"] == "NOT_INDEPENDENTLY_ATTESTED"

    ledger = EventLedger()
    prior_events = []
    if args.ledger.exists():
        for line_number, line in enumerate(args.ledger.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                raise ValueError(f"blank ledger line at {line_number}")
            prior_events.append(json.loads(line))

    # Rebuild prior entries through the official ledger API and require byte-level
    # semantic identity before appending anything new.
    for prior in prior_events:
        rebuilt = ledger.append(
            actor_id=prior["actor_id"],
            role=prior["role"],
            kind=prior["kind"],
            payload=prior["payload"],
        )
        if rebuilt != prior:
            raise ValueError(f"existing ledger event {prior.get('sequence')} does not reproduce")
    if not EventLedger.verify(ledger.events):
        raise ValueError("existing ledger hash chain is invalid")

    for prior in prior_events:
        prior_envelope = prior.get("payload", {}).get("envelope", {})
        prior_run_id = prior_envelope.get("source", {}).get("run_id")
        if prior_run_id == RUN_ID:
            raise ValueError("selected run is already present; refusing duplicate import")

    event = import_external_envelope(envelope, ledger, actor_id="epis-importer-01")
    assert event["kind"] == "EXTERNAL_EVIDENCE_IMPORTED"
    assert event["role"] == "EXTERNAL_EVIDENCE_IMPORTER"
    event_receipt = event["payload"]["receipt"]
    assert event_receipt["authentication_status"] == "NOT_AUTHENTICATED"
    assert event_receipt["validation_status"] == "NOT_EVALUATED"
    assert event_receipt["authorization_status"] == "NOT_AUTHORIZED"
    assert event_receipt["execution_attestation"] == "NOT_INDEPENDENTLY_ATTESTED"
    trust = event["payload"]["trust_boundary"]
    assert trust == {
        "authentication_status": "NOT_AUTHENTICATED",
        "validation_status": "NOT_EVALUATED",
        "authorization_status": "NOT_AUTHORIZED",
    }
    if not EventLedger.verify(ledger.events):
        raise AssertionError("ledger hash-chain verification failed")

    args.ledger.parent.mkdir(parents=True, exist_ok=True)
    args.ledger.write_text(ledger.to_jsonl(), encoding="utf-8")
    report = {
        "status": "OFFICIAL_RECEIVER_IMPORT_VERIFIED",
        "campaign_id": CAMPAIGN_ID,
        "source_workflow_run_id": 47252854155,
        "source_artifact_name": "ATANOR-AT004-001-47252854155-1",
        "source_revision": FROZEN_REVISION,
        "run_id": RUN_ID,
        "K": 0.5,
        "seed": 0,
        "dt": 0.1,
        "event_kind": event["kind"],
        "event_hash": event["event_hash"],
        "envelope_sha256": event_receipt["envelope_sha256"],
        "ledger_event_count": len(ledger.events),
        "ledger_chain_valid": True,
        "authentication_status": event_receipt["authentication_status"],
        "validation_status": event_receipt["validation_status"],
        "authorization_status": event_receipt["authorization_status"],
        "execution_attestation": event_receipt["execution_attestation"],
        "scientific_claim_status": boundary["scientific_claim_status"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(
        json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
