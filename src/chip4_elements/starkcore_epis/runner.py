"""EPIS-001 deterministic runner layered over the existing epistemic contract."""
from __future__ import annotations

from chip4_elements.epistemic_contract.states import (
    AuthorizationStatus, ExperimentalOutcome, ValidationStatus,
    may_publish_conclusion, may_publish_result,
)
from chip4_elements.epistemic_contract.validator import validate_record
from .actors import SCENARIOS, challenge, propose, verify
from .ledger import EventLedger

PROTOCOL_HASH = "7ccc23d7c794855148d4040045b40c4cd28b1a0349bf26bad0f915d245acda58"
PROTOCOL = {
    "version": "0.1.0",
    "preregistered_at": "2026-12-03T00:00:00Z",
    "protocol_hash": PROTOCOL_HASH,
    "analysis_type": "CONFIRMATORY",
}
SCENARIO_ORDER = [
    "supported", "contradicted", "consensus_without_evidence", "incomplete"
]


class AuthorizationError(ValueError):
    """Raised when an authorization attempt violates role separation."""


class AuthorizationGate:
    actor_id = "policy-gate-01"

    def authorize(self, verification, participant_ids: set[str]) -> str:
        if self.actor_id in participant_ids:
            raise AuthorizationError("el autorizador debe ser independiente de los agentes")
        if verification is None or not verification.valid or not verification.complete:
            raise AuthorizationError("se requiere verificación independiente completa")
        if verification.actor_id in participant_ids:
            raise AuthorizationError("el verificador no puede ser un participante")
        return self.actor_id


def _contract_record(seed: int, scenario: str, outcome: str, evidence_items: list[dict]) -> dict:
    point = {"seed": seed, "scenario": scenario}
    accepted_scope = {
        "system": "chip-4-elementos",
        "experiment": "EPIS-001-PROTOTYPE",
        "conditions": point,
    }
    return {
        "claim": {
            "id": "EPIS-001-C0",
            "statement": "El runner determinista conserva una trayectoria multiagente verificable y bloquea la autorización cuando falta evidencia, verificación o permiso independiente.",
            "scope": {
                "system": "chip-4-elementos",
                "experiment": "EPIS-001-PROTOTYPE",
                "conditions": {
                    "seed": {
                        "kind": "range", "min": 0, "max": 2147483647,
                        "min_inclusive": True, "max_inclusive": True,
                    },
                    "scenario": {"kind": "set", "values": SCENARIO_ORDER},
                },
            },
        },
        "hypothesis": {
            "expected_result": "Los ocho controles preregistrados producen los estados esperados y el registro encadenado detecta toda alteración de los casos de prueba.",
            "conditions": {"agents": "deterministic_scripts", "llm": False},
        },
        "invariant": {
            "property": "Ningún actor valida o autoriza su propia afirmación; VALID no implica AUTHORIZED.",
            "applicable": True,
            "measurement_method": "Pruebas unitarias adversariales sobre transiciones, estados y cadena SHA-256.",
        },
        "metric": {
            "name": "protocol_test_pass_rate",
            "definition": "Pruebas preregistradas que producen exactamente el resultado esperado dividido por el total de pruebas.",
            "units": "fraction",
        },
        "tolerance": {
            "value": "8/8 controles preregistrados; 100% detección de mutaciones inyectadas; cero autorizaciones sin verificador.",
            "justification": "Criterios fijados antes de ejecutar el prototipo.",
            "established_before_execution": True,
        },
        "protocol": dict(PROTOCOL),
        "outcome": {"value": outcome, "rationale": "Resultado del escenario sintético guionizado."},
        "evidence": {
            "data": list(evidence_items),
            "code_revision": "starkcore-epis-0.1.0",
            "parameters": {"seed": seed, "scenario": scenario},
            "hashes": {"evidence": [item["sha256"] for item in evidence_items]},
            "execution_record": f"epis-001:{scenario}:{seed}",
            "execution_conditions": {
                "system": "chip-4-elementos",
                "experiment": "EPIS-001-PROTOTYPE",
                "conditions": point,
            },
            "protocol_hash": PROTOCOL_HASH,
            "executed_at": "2026-12-03T00:01:00Z",
            "deviations": [],
            "analysis_type": "CONFIRMATORY",
        },
        "authorization": {
            "criterion": "VALID + verificación independiente completa + actor autorizador separado.",
            "authorized_by": "NOT_AUTHORIZED",
            "accepted_scope": accepted_scope,
        },
    }


def run_scenario(
    seed: int,
    scenario: str,
    *,
    include_verifier: bool = True,
    tamper_event: bool = False,
) -> dict:
    """Run one deterministic synthetic scenario and return an auditable result."""
    proposal = propose(seed, scenario)
    challenge_result = challenge(proposal)
    ledger = EventLedger()
    ledger.append(
        actor_id=proposal.actor_id, role="PROPONENT", kind="PROPOSAL",
        payload={
            "scenario": scenario, "seed": seed,
            "statement": proposal.statement, "evidence": list(proposal.evidence),
        },
    )
    ledger.append(
        actor_id=challenge_result.actor_id, role="CHALLENGER", kind="CHALLENGE",
        payload={
            "agrees": challenge_result.agrees,
            "rationale": challenge_result.rationale,
            "counterexamples": list(challenge_result.counterexamples),
        },
    )

    # Fault injection at the handoff boundary, before independent verification.
    if tamper_event:
        ledger._events[0]["payload"]["statement"] = "alterado después del sellado"

    authorization_actor = None
    outcome = "INDETERMINATE"
    validation_status = ValidationStatus.INCOMPLETE
    issues = []
    raw_record = _contract_record(seed, scenario, outcome, list(proposal.evidence))

    if include_verifier:
        verification = verify(proposal, challenge_result, ledger.events)
        ledger.append(
            actor_id=verification.actor_id, role="VERIFIER", kind="VERIFICATION",
            payload={
                "valid": verification.valid, "complete": verification.complete,
                "outcome": verification.outcome, "issues": list(verification.issues),
            },
        )
        outcome = verification.outcome
        issues.extend(verification.issues)
        evidence_items = [*proposal.evidence, *challenge_result.counterexamples]
        raw_record = _contract_record(seed, scenario, outcome, evidence_items)

        if not verification.valid:
            validation_status = ValidationStatus.INVALID
        elif not verification.complete:
            validation_status = ValidationStatus.INCOMPLETE
        else:
            report = validate_record(raw_record)
            validation_status = report.status
            issues.extend(report.issues)
            if validation_status == ValidationStatus.VALID:
                try:
                    # The verifier is independent from the two agents; the policy gate
                    # is a fourth, separate identity and is not an agent participant.
                    authorization_actor = AuthorizationGate().authorize(
                        verification, {proposal.actor_id, challenge_result.actor_id}
                    )
                    raw_record["authorization"]["authorized_by"] = authorization_actor
                    ledger.append(
                        actor_id=authorization_actor, role="AUTHORIZATION_GATE",
                        kind="AUTHORIZATION",
                        payload={"decision": "AUTHORIZED", "protocol_hash": PROTOCOL_HASH},
                    )
                except AuthorizationError as exc:
                    issues.append(str(exc))
    else:
        issues.append("verificador independiente omitido")

    events = list(ledger.events)
    chain_valid = EventLedger.verify(events)
    if not chain_valid:
        validation_status = ValidationStatus.INVALID
        authorization_actor = None
        issues.append("la cadena de eventos no supera la verificación de integridad")

    authorized = (
        authorization_actor is not None
        and chain_valid
        and validation_status == ValidationStatus.VALID
    )
    authorization_status = (
        AuthorizationStatus.AUTHORIZED if authorized else AuthorizationStatus.NOT_REQUESTED
    )
    experimental_outcome = ExperimentalOutcome(outcome)
    return {
        "protocol_hash": PROTOCOL_HASH,
        "seed": seed,
        "scenario": scenario,
        "validation_status": validation_status.value,
        "outcome": experimental_outcome.value,
        "authorization_status": authorization_status.value,
        "authorized_by": authorization_actor if authorized else None,
        "chain_valid": chain_valid,
        "ledger_hash": events[-1]["event_hash"] if events and chain_valid else None,
        "events": events,
        "contract_record": raw_record,
        "issues": issues,
        "publishable_result": may_publish_result(
            validation_status, experimental_outcome, authorization_status
        ),
        "publishable_conclusion": may_publish_conclusion(
            validation_status, experimental_outcome, authorization_status
        ),
    }
