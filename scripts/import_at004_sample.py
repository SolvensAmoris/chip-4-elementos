#!/usr/bin/env python3
"""Validate and import one explicitly allowlisted AT-004 sample through EPIS."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

FROZEN_REVISION = "9d9898709d508f55f7edf778a24b88dd8c9b02d2"
CAMPAIGN_ID = "ATANOR-AT004-001"
CAMPAIGN_PROTOCOL = "ATANOR-AT004-001-AMENDMENT-01-v1.0.0"
SAMPLES = {
    "0.2": {
        "run_id": "9ea70012fdcbc5b236256852fdf7863bf719d643600d5bf4d857c282449ed778",
        "manifest_sha256": "7baac25541f765f9a40600577ec8e39231382238b7f0484e9254d6ba0f883fae",
        "results_sha256": "4cab1f1db96c76c229d59eddcf185d355780bf36b6414759ac1843f751c76024",
    },
    "0.85": {
        "run_id": "ac2ee4e518c3446b9a980dce2f7fa719e59d3427b6c73d1ee022ee048504b7d1",
        "manifest_sha256": "6961371c752597132eeaf76fc7919339c72c9500d62e72bdb4547560cf044e90",
        "results_sha256": "85cd8ffb70cfa1017b1ea6a4eafa41587e38a261a489a8ca6445c4a9c3c28222",
    },
}


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", required=True, choices=sorted(SAMPLES))
    parser.add_argument("--campaign-root", required=True, type=Path)
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument("--envelope", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()

    sample = SAMPLES[args.sample]
    run_id = sample["run_id"]
    campaign = read_json(args.campaign_root / "campaign-manifest.json")
    summary_path = args.campaign_root / "summary.json"
    assert campaign.get("schema") == "AT-004-campaign-manifest-v1.0"
    assert campaign.get("campaign_id") == CAMPAIGN_ID
    assert campaign.get("protocol") == CAMPAIGN_PROTOCOL
    assert campaign.get("source_revision") == FROZEN_REVISION
    assert campaign.get("run_count") == 90
    assert run_id in campaign.get("run_ids", [])
    assert sha256(summary_path) == campaign.get("summary_sha256")

    manifest_path = args.bundle / "manifest.json"
    results_path = args.bundle / "results.json"
    manifest = read_json(manifest_path)
    assert manifest.get("schema") == "AT-004-run-manifest-v0.2"
    assert manifest.get("source_revision") == FROZEN_REVISION
    assert manifest.get("run_id") == run_id
    assert manifest.get("seed") == 0
    assert manifest.get("K") == float(args.sample)
    assert manifest.get("config", {}).get("dt") == 0.1
    assert sha256(manifest_path) == sample["manifest_sha256"]
    assert sha256(results_path) == sample["results_sha256"]
    assert manifest["artifacts"]["results.json"]["sha256"] == sample["results_sha256"]
    assert manifest["artifacts"]["results.json"]["bytes"] == results_path.stat().st_size

    envelope = read_json(args.envelope)
    assert envelope.get("source", {}).get("run_id") == run_id
    assert envelope.get("source", {}).get("source_revision") == FROZEN_REVISION
    assert envelope.get("source", {}).get("campaign_protocol") == CAMPAIGN_PROTOCOL
    assert envelope.get("subject", {}).get("seed") == 0
    assert envelope.get("subject", {}).get("K") == float(args.sample)
    boundary = envelope.get("epistemic_boundary", {})
    assert boundary.get("validation_status") == "NOT_EVALUATED"
    assert boundary.get("authorization_status") == "NOT_AUTHORIZED"
    assert boundary.get("execution_attestation") == "NOT_INDEPENDENTLY_ATTESTED"
    assert boundary.get("scientific_claim_status") == "NOT_EVALUATED"

    from chip4_elements.starkcore_epis.external import (
        import_external_envelope, verify_external_envelope,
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
    for prior in prior_events:
        rebuilt = ledger.append(
            actor_id=prior["actor_id"], role=prior["role"],
            kind=prior["kind"], payload=prior["payload"],
        )
        if rebuilt != prior:
            raise ValueError(f"existing ledger event {prior.get('sequence')} does not reproduce")
    if not EventLedger.verify(ledger.events):
        raise ValueError("existing ledger hash chain is invalid")
    for prior in prior_events:
        prior_run = prior.get("payload", {}).get("envelope", {}).get("source", {}).get("run_id")
        if prior_run == run_id:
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
        "run_id": run_id, "K": float(args.sample), "seed": 0, "dt": 0.1,
        "event_kind": event["kind"], "event_hash": event["event_hash"],
        "envelope_sha256": event_receipt["envelope_sha256"],
        "ledger_event_count": len(ledger.events), "ledger_chain_valid": True,
        "authentication_status": event_receipt["authentication_status"],
        "validation_status": event_receipt["validation_status"],
        "authorization_status": event_receipt["authorization_status"],
        "execution_attestation": event_receipt["execution_attestation"],
        "scientific_claim_status": boundary["scientific_claim_status"],
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
