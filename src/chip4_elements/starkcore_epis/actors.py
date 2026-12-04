"""Deterministic roles; proposal evidence is computed by the real EXP-003 engine."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib

from chip4_elements.operators import as_grid, exp003
from .ledger import canonical_bytes, EventLedger


SCENARIOS = {
    "supported",
    "contradicted",
    "consensus_without_evidence",
    "incomplete",
}
EXP003_INPUT = [
    [0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0],
    [0, 0, 2, 0, 0],
    [0, 0, 0, 0.5, 0],
    [0, 0, 0, 0, 0],
]
EXP003_PARAMETERS = {"alpha": 0.1, "fraction": 0.1}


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


def _seal_evidence(source: dict) -> dict:
    return {**source, "sha256": hashlib.sha256(canonical_bytes(source)).hexdigest()}


def _run_exp003(seed: int) -> dict:
    computed = exp003(as_grid(EXP003_INPUT), **EXP003_PARAMETERS)
    return _seal_evidence({
        "source_id": "EXP-003-observation",
        "seed": seed,
        "input": EXP003_INPUT,
        "parameters": EXP003_PARAMETERS,
        "metrics": computed["metrics"],
    })


def propose(seed: int, scenario: str) -> Proposal:
    if not isinstance(seed, int) or isinstance(seed, bool) or not 0 <= seed <= 2147483647:
        raise ValueError("seed fuera del rango preregistrado")
    if scenario not in SCENARIOS:
        raise ValueError("scenario fuera del conjunto preregistrado")
    if scenario in {"supported", "contradicted"}:
        evidence = (_run_exp003(seed),)
        l1 = evidence[0]["metrics"]["l1"]
        if scenario == "supported":
            statement = f"EXP-003 produce una distancia L1 positiva ({l1:.12g}) para la entrada sintética fijada."
        else:
            # Deliberate false claim: the challenger must expose the contradiction.
            statement = "La distancia L1 de EXP-003 es exactamente cero para la entrada sintética fijada."
    else:
        evidence = ()
        statement = "La hipótesis no cuenta con evidencia suficiente."
    return Proposal("proponent-01", scenario, seed, statement, evidence)


def challenge(proposal: Proposal) -> Challenge:
    if proposal.scenario == "contradicted":
        observation = proposal.evidence[0]
        counterexample = _seal_evidence({
            "source_id": "EXP-003-counterexample",
            "seed": proposal.seed,
            "observation_sha256": observation["sha256"],
            "claim": "L1 == 0",
            "observed_l1": observation["metrics"]["l1"],
        })
        return Challenge(
            "challenger-01", False, (counterexample,),
            "La ejecución de EXP-003 produce L1 > 0; contradice la afirmación L1 == 0.",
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
        try:
            source = {key: value for key, value in item.items() if key != "sha256"}
            expected = hashlib.sha256(canonical_bytes(source)).hexdigest()
            if item.get("sha256") != expected:
                issues.append("digest de evidencia inconsistente")
        except (TypeError, ValueError):
            issues.append("evidencia malformada o no serializable")

    if proposal.evidence:
        observation = proposal.evidence[0]
        try:
            recomputed = exp003(
                as_grid(observation["input"]), **observation["parameters"]
            )["metrics"]
            if recomputed != observation["metrics"]:
                issues.append("el verificador no reproduce las métricas EXP-003")
        except (KeyError, TypeError, ValueError):
            issues.append("no se pudo reconstruir la ejecución EXP-003")

    if challenge_result.counterexamples:
        counterexample = challenge_result.counterexamples[0]
        if not proposal.evidence:
            issues.append("el contraejemplo no tiene observación de origen")
        elif (
            counterexample.get("observation_sha256") != proposal.evidence[0]["sha256"]
            or counterexample.get("claim") != "L1 == 0"
            or counterexample.get("observed_l1") != proposal.evidence[0]["metrics"]["l1"]
            or counterexample.get("observed_l1", 0) <= 0
        ):
            issues.append("el contraejemplo no corresponde a las métricas EXP-003")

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
