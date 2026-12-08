"""Safe interpretation and append-only controls for documentary outputs.

These helpers validate traceability boundaries. They do not assess truth or
approve/publish a response.
"""
from __future__ import annotations

from copy import deepcopy


def validate_append_only_changes(existing: list[dict], proposed: list[dict]) -> bool:
    """Require a new history to preserve the complete prior sequence verbatim."""
    if not isinstance(existing, list) or not isinstance(proposed, list):
        raise ValueError("change histories must be lists")
    if len(proposed) < len(existing) or proposed[:len(existing)] != existing:
        raise ValueError("DOC_CHANGE_HISTORY_NOT_APPEND_ONLY")
    return True


def interpret_audit_run(audit_run: dict) -> dict:
    """Expose execution status without converting it into claim truth."""
    if not isinstance(audit_run, dict):
        raise ValueError("audit_run must be an object")
    status = audit_run.get("execution_status")
    if status not in {"INCOMPLETE", "INVALID", "VALID", "BLOCKED"}:
        raise ValueError("AUDIT_RUN_STATUS_INVALID")
    if "claims_truth" in audit_run or "truth_status" in audit_run:
        raise ValueError("AUDIT_RUN_CANNOT_ASSERT_CLAIM_TRUTH")
    return {
        "execution_status": status,
        "claims_truth": "NOT_ASSESSED",
        "authorization": "NOT_GRANTED",
    }


def validate_response_draft(draft: dict, claims: list[dict]) -> dict:
    """Require every structured assertion in a draft to resolve to known claims."""
    required = (
        "response_id", "case_id", "audit_run_id", "target_publication_id",
        "text", "claim_refs", "caveats", "assertions",
    )
    if not isinstance(draft, dict) or any(k not in draft for k in required):
        raise ValueError("RESPONSE_DRAFT_INCOMPLETE")
    if not isinstance(draft["text"], str) or not draft["text"].strip():
        raise ValueError("RESPONSE_TEXT_EMPTY")
    known = {c.get("claim_id") for c in claims if isinstance(c, dict)}
    refs = draft["claim_refs"]
    if not isinstance(refs, list) or not refs or not set(refs).issubset(known):
        raise ValueError("RESPONSE_CLAIM_REFS_INVALID")
    if not isinstance(draft["caveats"], list) or not isinstance(draft["assertions"], list) or not draft["assertions"]:
        raise ValueError("RESPONSE_ASSERTIONS_OR_CAVEATS_INVALID")
    used = set()
    for assertion in draft["assertions"]:
        if not isinstance(assertion, dict) or not isinstance(assertion.get("text"), str):
            raise ValueError("RESPONSE_ASSERTION_INVALID")
        assertion_refs = assertion.get("claim_refs")
        if not isinstance(assertion_refs, list) or not assertion_refs:
            raise ValueError("RESPONSE_ASSERTION_UNSUPPORTED")
        if not set(assertion_refs).issubset(known):
            raise ValueError("RESPONSE_ASSERTION_UNKNOWN_CLAIM")
        used.update(assertion_refs)
    if not used.issubset(set(refs)):
        raise ValueError("RESPONSE_TOP_LEVEL_REFS_INCOMPLETE")
    return {
        "response_id": draft["response_id"],
        "assertion_count": len(draft["assertions"]),
        "claim_refs": sorted(used),
        "approval_status": "DRAFT",
        "published": False,
    }
