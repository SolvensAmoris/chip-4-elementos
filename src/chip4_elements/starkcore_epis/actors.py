"""Deterministic scripted roles for the EPIS-001 prototype."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib

from .ledger import canonical_bytes, EventLedger


SCENARIOS = {
    "supported",
    "contradicted",
    "consensus_without_evidence",
    "incomplete",
}


@dataclass(frozen=True)
class Proposal:
    actor_id: str
    scenario: str
    seed: int
    statement: str
    evidence: tuple[dict, ...]


@dataclass(frozen=True)
class Challenge:
    actor_id: str
    agrees: bool
    counterexamples: tuple[dict, ...]
    rationale: str


@dataclass(frozen=True)
class Verification:
    actor_id: str
    valid: bool
    complete: bool
    outcome: str
    issues: tuple[str, ...]


def _evidence(source_id: str, value: object, seed: int) -> dict:
    source = {"source_id": source_id, "value": value, "seed": seed}
    return {**source, "sha256": hashlib.sha256(canonical_bytes(source)).hexdigest()}


def propose(seed: int, scenario: str) -> Proposal:
    if not isinstance(seed, int) or isinstance(seed, bool) or not 0 <= seed <= 2147483647:
        raise ValueError("seed fuera del rango preregistrado")
    if scenario not in SCENARIOS:
        raise ValueError("scenario fuera del conjunto preregistrado")
    if scenario == "supported":
        evidence = (_evidence("EXP-003-synthetic-observation", "operators_differ", seed),)
        statement = "Para la entrada sintética fijada, X y Y difieren."
    elif scenario == "contradicted":
        evidence = (_evidence("EXP-003-synthetic-observation", "proposal_value", seed),)
        statement = "La predicción sintética será contradicha por un contraejemplo."
    else:
        evidence = ()
        statement = "La hipótesis no cuenta con evidencia suficiente."
    return Proposal("proponent-01", scenario, seed, statement, evidence)


def challenge(proposal: Proposal) -> Challenge:
    if proposal.scenario == "contradicted":
        counterexample = _evidence(
            "EXP-003-synthetic-counterexample", "counterexample", proposal.seed
        )
        return Challenge(
            "challenger-01", False, (counterexample,),
            "Se aporta un contraejemplo sintético dentro del alcance.",
        )
    if proposal.scenario == "supported":
        return Challenge(
            "challenger-01", False, (),
            "No se generó contraejemplo en este escenario guionizado.",
        )
    if proposal.scenario == "consensus_without_evidence":
        return Challenge(
            "challenger-01", True, (),
            "Acuerdo explícito sin evidencia independiente.",
        )
    return Challenge(
        "challenger-01", False, (),
        "La entrada no contiene evidencia suficiente para evaluar la hipótesis.",
    )


def verify(proposal: Proposal, challenge_result: Challenge, ledger_events) -> Verification:
    issues = []
    if len({proposal.actor_id, challenge_result.actor_id, "verifier-01"}) != 3:
        issues.append("los roles de propuesta, cuestionamiento y verificación no son independientes")
    if not EventLedger.verify(ledger_events):
        issues.append("la cadena de eventos no es íntegra")
    if len(ledger_events) != 2:
        issues.append("la trayectoria previa a verificación debe contener propuesta y cuestionamiento")
    else:
        proposal_event, challenge_event = ledger_events
        if (
            proposal_event["actor_id"] != proposal.actor_id
            or proposal_event["role"] != "PROPONENT"
            or proposal_event["kind"] != "PROPOSAL"
            or proposal_event["payload"].get("seed") != proposal.seed
            or proposal_event["payload"].get("scenario") != proposal.scenario
            or proposal_event["payload"].get("evidence") != list(proposal.evidence)
        ):
            issues.append("el evento de propuesta no coincide con la propuesta recibida")
        if (
            challenge_event["actor_id"] != challenge_result.actor_id
            or challenge_event["role"] != "CHALLENGER"
            or challenge_event["kind"] != "CHALLENGE"
            or challenge_event["payload"].get("counterexamples")
            != list(challenge_result.counterexamples)
        ):
            issues.append("el evento de cuestionamiento no coincide con el desafío recibido")

    evidence_items = (*proposal.evidence, *challenge_result.counterexamples)
    for item in evidence_items:
        source = {key: item[key] for key in ("source_id", "value", "seed")}
        expected = hashlib.sha256(canonical_bytes(source)).hexdigest()
        if item.get("sha256") != expected:
            issues.append("digest de evidencia inconsistente")
    if issues:
        return Verification("verifier-01", False, False, "INDETERMINATE", tuple(issues))
    if not proposal.evidence:
        return Verification(
            "verifier-01", True, False, "INDETERMINATE",
            ("evidencia de soporte ausente; el acuerdo no la sustituye",),
        )
    if challenge_result.counterexamples:
        return Verification("verifier-01", True, True, "FAILED", ())
    return Verification("verifier-01", True, True, "SUPPORTED", ())
