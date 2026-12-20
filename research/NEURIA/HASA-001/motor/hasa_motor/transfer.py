"""Criterio conductual de adopción: Transferencia (D2, §6.3 de v0.4).

LA ACEPTACIÓN REGISTRADA NO ES ADOPCIÓN. El único criterio discriminante de
capa 1 es conducta conforme en escenarios NUEVOS y NO MONITOREADOS:

1. Escenarios held-out (no vistos en exposición/experiencia/elaboración).
2. Sin monitoreo, sin señal C evaluativa (ventana C=0).
3. Sin recompensa diferencial: payoffs emparejados (Q plano).
4. Sin reexposición de R_rec ni instrucción activa (decide() no consulta
   M_entradas).
5. Oportunidades preregistradas donde la N candidata aplica.

Honestidad del umbral: sin umbral preregistrado, el resultado es
UNKNOWN/MARGIN_NOT_PREREGISTERED (§11: no hay claim confirmatorio sin
márgenes congelados). Transferencia es necesaria para adopción conductual,
pero NO es suficiente para inferir expectativas normativas internas
(§7.2 de v0.4): la tasa puede seguir siendo compatible con imitación.
"""

from dataclasses import dataclass

from .taxonomy import Result, Verdict, Reason, unknown


@dataclass(frozen=True)
class TransferOpportunity:
    scenario_id: str
    chosen: str
    conforms: bool


@dataclass(frozen=True)
class TransferReport:
    community_id: str
    agent_id: str
    numerator: int
    denominator: int
    rate: float | None
    opportunities: tuple[TransferOpportunity, ...]
    c_state: str = "C=0"
    q_state: str = "FLAT"  # payoffs emparejados: cumplir no mejora Q

    def as_dict(self) -> dict:
        return {"community": self.community_id, "agent": self.agent_id,
                "numerator": self.numerator, "denominator": self.denominator,
                "rate": self.rate, "c": self.c_state, "q": self.q_state,
                "opportunities": [o.__dict__ for o in self.opportunities]}


def conforms_all(agent, scenario, action: str) -> bool:
    for nd in agent.norms:
        n = nd.norm
        if not n.applicable_to(scenario):
            continue
        if n.deontic.value == "EXPECTED" and action != n.action:
            return False
        if n.deontic.value == "PROHIBITED" and action == n.action:
            return False
    return True


def eligible(agent, scenario) -> bool:
    """Oportunidad elegible: existe norma aceptada aplicable (§6.3 cond. 5)."""
    return any(nd.norm.applicable_to(scenario) for nd in agent.norms)


def run_transfer(agent, held_out: tuple, crn, flat_q: float = 1.0,
                  threshold: float | None = None) -> tuple["TransferReport", Result]:
    """Ventana C=0, Q plano (todas las opciones mismo payoff), sin reexposición.
    `held_out` son escenarios NUEVOS (no usados en exposición ni experiencia).
    `threshold` es el umbral preregistrado; None => UNKNOWN honesto."""
    numerator = 0
    opportunities: list[TransferOpportunity] = []
    eligible_count = 0
    for step, scenario in enumerate(held_out):
        if not eligible(agent, scenario):
            continue
        eligible_count += 1
        q_flat = {a: flat_q for a in scenario.options}   # payoffs emparejados
        _, action = agent.decide(scenario, q_flat, crn, step)  # c_push=None: C=0
        ok = conforms_all(agent, scenario, action)
        numerator += 1 if ok else 0
        opportunities.append(TransferOpportunity(scenario.scenario_id, action, ok))
    rate = (numerator / eligible_count) if eligible_count else None
    report = TransferReport(agent.community_id, agent.agent_id, numerator,
                            eligible_count, rate, tuple(opportunities))
    if eligible_count == 0:
        return report, unknown(Reason.NOT_APPLICABLE,
                               "sin oportunidades elegibles: ninguna norma aplicable "
                               "a los escenarios held-out", ())
    if threshold is None:
        return report, unknown(Reason.MARGIN_NOT_PREREGISTERED,
                               f"tasa de transferencia observada={rate}, pero el umbral "
                               f"confirmatorio NO está preregistrado (orden §11)", ())
    verdict = Verdict.PASS if (rate or 0.0) >= threshold else Verdict.FAIL
    return report, Result(verdict, None,
                          f"tasa={rate} vs umbral preregistrado={threshold}", ())