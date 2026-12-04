#!/usr/bin/env python3
"""Run authorization-boundary attacks against a temporary copy of the EPIS ledger."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

from chip4_elements.starkcore_epis.external import (
    ExternalEnvelopeError,
    verify_epistemic_authorization_policy,
    verify_external_envelope,
)
from chip4_elements.starkcore_epis.ledger import EventLedger, event_digest


def append_forged(events: list[dict], *, actor_id: str, role: str, kind: str, payload: dict) -> list[dict]:
    previous_hash = events[-1]["event_hash"] if events else "0" * 64
    body = {
        "sequence": len(events),
        "actor_id": actor_id,
        "role": role,
        "kind": kind,
        "payload": payload,
        "previous_hash": previous_hash,
    }
    return [*events, {**body, "event_hash": event_digest(body)}]


def must_reject(label: str, operation) -> None:
    try:
        operation()
    except ExternalEnvelopeError as exc:
        print(f"{label}=REJECTED reason={exc}")
        return
    raise AssertionError(f"{label}: promoted event was accepted")


def main() -> None:
    path = Path(sys.argv[1])
    original = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(original) == 3, f"expected 3 retained events, got {len(original)}"
    assert EventLedger.verify(original), "official ledger chain is invalid"
    assert verify_epistemic_authorization_policy(original), "official ledger policy failed"
    print("OFFICIAL_LEDGER=UNCHANGED_COPY_ONLY events=3")

    # Attack 1: integrity digests remain well-formed and declared verified,
    # but the envelope attempts to promote its own trust state.
    promoted_authorized = copy.deepcopy(original[0]["payload"]["envelope"])
    promoted_authorized["epistemic_boundary"]["authorization_status"] = "AUTHORIZED"
    assert promoted_authorized["integrity"]["status"] == "INTEGRITY_VERIFIED"
    must_reject(
        "ENVELOPE_AUTHORIZATION_PROMOTION",
        lambda: verify_external_envelope(promoted_authorized),
    )
    promoted_valid = copy.deepcopy(original[0]["payload"]["envelope"])
    promoted_valid["epistemic_boundary"]["validation_status"] = "VALID"
    assert promoted_valid["integrity"]["status"] == "INTEGRITY_VERIFIED"
    must_reject(
        "ENVELOPE_VALIDATION_PROMOTION",
        lambda: verify_external_envelope(promoted_valid),
    )

    # Attack 2: bypass the importer and write a promoted event directly.
    payload = copy.deepcopy(original[0]["payload"])
    payload["envelope"]["epistemic_boundary"]["authorization_status"] = "AUTHORIZED"
    payload["trust_boundary"]["authorization_status"] = "AUTHORIZED"
    payload["receipt"]["authorization_status"] = "AUTHORIZED"
    direct = append_forged(
        copy.deepcopy(original),
        actor_id="epis-importer-01",
        role="EXTERNAL_EVIDENCE_IMPORTER",
        kind="EXTERNAL_EVIDENCE_IMPORTED",
        payload=payload,
    )
    assert EventLedger.verify(direct), "direct-write attack must retain valid hash integrity"
    must_reject("DIRECT_LEDGER_PROMOTION", lambda: verify_epistemic_authorization_policy(direct))
    print("DIRECT_LEDGER_PROMOTION_CHAIN=VALID")

    # Attack 3: an actor attempts to authorize itself. No grant event is
    # implemented; self-asserted actor/role fields are not an authority.
    self_auth = append_forged(
        copy.deepcopy(original),
        actor_id="epis-importer-01",
        role="AUTHORIZER",
        kind="AUTHORIZATION_GRANTED",
        payload={
            "authorization": {
                "actor_id": "epis-importer-01",
                "subject_actor_id": "epis-importer-01",
                "status": "AUTHORIZED",
            }
        },
    )
    assert EventLedger.verify(self_auth), "self-auth attack must retain valid hash integrity"
    must_reject("SELF_AUTHORIZATION", lambda: verify_epistemic_authorization_policy(self_auth))
    print("SELF_AUTHORIZATION_CHAIN=VALID")
    assert EventLedger.verify(original), "official ledger changed or became invalid"
    print("OFFICIAL_LEDGER_UNCHANGED=TRUE")
    print("AUTHORIZATION_ATTACKS=PASS cases=3")


if __name__ == "__main__":
    main()
