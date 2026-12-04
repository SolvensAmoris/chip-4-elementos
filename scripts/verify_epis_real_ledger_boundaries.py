#!/usr/bin/env python3
"""Assert epistemic trust boundaries on every retained external EPIS event."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from chip4_elements.starkcore_epis.ledger import EventLedger

EXPECTED = {
    "authentication_status": "NOT_AUTHENTICATED",
    "validation_status": "NOT_EVALUATED",
    "authorization_status": "NOT_AUTHORIZED",
}
EXPECTED_ENVELOPE = {
    "validation_status": "NOT_EVALUATED",
    "authorization_status": "NOT_AUTHORIZED",
    "execution_attestation": "NOT_INDEPENDENTLY_ATTESTED",
    "scientific_claim_status": "NOT_EVALUATED",
}


def main() -> None:
    path = Path(sys.argv[1])
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(events) == 3, f"expected exactly 3 retained events, got {len(events)}"
    assert EventLedger.verify(events), "ledger chain verification failed"

    for expected_sequence, event in enumerate(events):
        assert event.get("sequence") == expected_sequence, (
            f"unexpected sequence at event index {expected_sequence}"
        )
        assert event.get("kind") == "EXTERNAL_EVIDENCE_IMPORTED"
        payload = event.get("payload")
        assert isinstance(payload, dict), f"event {expected_sequence}: payload missing"

        for location_name, record in (
            ("receipt", payload.get("receipt")),
            ("trust_boundary", payload.get("trust_boundary")),
        ):
            assert isinstance(record, dict), (
                f"event {expected_sequence}: {location_name} missing"
            )
            for key, expected in EXPECTED.items():
                actual = record.get(key)
                assert actual == expected, (
                    f"event {expected_sequence}: {location_name}.{key}="
                    f"{actual!r}, expected {expected!r}"
                )

        envelope = payload.get("envelope")
        assert isinstance(envelope, dict), f"event {expected_sequence}: envelope missing"
        boundary = envelope.get("epistemic_boundary")
        assert isinstance(boundary, dict), (
            f"event {expected_sequence}: envelope epistemic_boundary missing"
        )
        for key, expected in EXPECTED_ENVELOPE.items():
            actual = boundary.get(key)
            assert actual == expected, (
                f"event {expected_sequence}: envelope.epistemic_boundary.{key}="
                f"{actual!r}, expected {expected!r}"
            )
        print(
            f"EPISTEMIC_BOUNDARY=PASS sequence={expected_sequence} "
            f"run_id={payload['receipt']['run_id']} "
            "authentication=NOT_AUTHENTICATED "
            "validation=NOT_EVALUATED authorization=NOT_AUTHORIZED"
        )

    print(f"EPISTEMIC_BOUNDARIES=PASS events={len(events)}")


if __name__ == "__main__":
    main()
