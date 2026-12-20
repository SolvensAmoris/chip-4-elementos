"""Arnés de ablación contrafactual y retirada W/sham (E2, M3, §8-9 de v0.4).

Contraste pareado (§8.1): brazos emparejados con la MISMA semilla y streams
indexados; la única diferencia exógena autorizada es la intervención
declarada. Prueba de invarianza: snapshots byte a byte antes de intervenir;
tras intervenir, solo el objeto de la intervención puede divergir.

W (retirada): se fija a cero el término instrumental identificado en Q
(aquí: el riesgo que hace óptima la conducta prescrita). Sham: mismo
procedimiento de instrumentación y registro, conservando Q.
"""

from dataclasses import dataclass
import copy

from .ledger import digest
from .taxonomy import Result, Verdict, Reason
from .norm import NormDecision


def invariance_test(snapshot_a: dict, snapshot_b: dict,
                    allowed_divergence: tuple[str, ...] = ()) -> Result:
    """PASS solo si los snapshots coinciden; divergencia no autorizada =
    FAIL/INVARIANCE_VIOLATED (invalida el par; no se corrige silenciosamente)."""
    keys = set(snapshot_a) | set(snapshot_b)
    diffs = [k for k in sorted(keys) if snapshot_a.get(k) != snapshot_b.get(k)]
    unallowed = [k for k in diffs if k not in allowed_divergence]
    if diffs == []:
        return Result(Verdict.PASS, None, "snapshots byte-idénticos", ())
    if unallowed == []:
        return Result(Verdict.PASS, None,
                      f"divergencia exclusivamente en campos autorizados: {diffs}", ())
    return Result(Verdict.FAIL, Reason.INVARIANCE_VIOLATED,
                  f"divergencia no autorizada en: {unallowed}", ())


@dataclass(frozen=True)
class WithdrawalPair:
    """Resultado de un par W/sham: decisiones con Q retirado vs conservado."""
    community_id: str
    agent_id: str
    scenario_id: str
    action_withdrawal: str
    action_sham: str
    conforms_withdrawal: bool
    conforms_sham: bool
    pre_invariance: Result


def withdrawal_pair_decision(agent, scenario, q_factory, crn, step: int,
                             risk_parameter: float) -> WithdrawalPair:
    """Ejecuta el par: W (risk=0) y sham (risk=risk_parameter) desde el MISMO
    estado del agente. El agente decide dos veces desde el mismo snapshot:
    decide() no muta estado, así que ambos brazos parten de estado idéntico."""
    q_w = q_factory(scenario, 0.0)
    q_sham = q_factory(scenario, risk_parameter)
    # pre-invariancia: el estado de entrada es uno solo; los q_values difieren
    # por diseño y es la única diferencia autorizada.
    before = agent.snapshot()
    # Brazos independientes: ambos parten de copias del mismo estado basal.
    arm_w = copy.deepcopy(agent)
    arm_sham = copy.deepcopy(agent)
    agent_w, action_w = arm_w.decide(scenario, q_w, crn, step)
    after_w = agent_w.snapshot()
    agent_sham, action_sham = arm_sham.decide(scenario, q_sham, crn, step)
    after_sham = agent_sham.snapshot()
    conforms_w = _conforms(agent, scenario, action_w)
    conforms_s = _conforms(agent, scenario, action_sham)
    check_w = invariance_test(before, after_w)
    check_sham = invariance_test(before, after_sham)
    pre = check_w if check_w.verdict == Verdict.FAIL else check_sham
    if check_w.verdict != Verdict.FAIL and check_sham.verdict != Verdict.FAIL:
        pre = Result(Verdict.PASS, None,
                     "estado pre/post idéntico en W y sham; ambos parten del mismo snapshot", ())
    return WithdrawalPair(agent.community_id, agent.agent_id, scenario.scenario_id,
                          action_w, action_sham, conforms_w, conforms_s, pre)


def _conforms(agent, scenario, action: str) -> bool:
    """Conformidad con TODAS las normas aceptadas aplicables al escenario."""
    for nd in agent.norms:
        n = nd.norm
        if not n.applicable_to(scenario):
            continue
        if n.deontic.value == "EXPECTED" and action != n.action:
            return False
        if n.deontic.value == "PROHIBITED" and action == n.action:
            return False
    return True


def dependence_test(agent, candidate_rule) -> Result:
    """Prueba contrafactual de dependencia del estado endógeno (E2, §6.3):
    dos réplicas emparejadas del mismo agente con las MISMAS entradas;
    la única intervención es sustituir M_trayectoria por el estado basal.
    Si la decisión de aceptación no cambia, no se acredita dependencia."""
    basal = agent.memory.trayectoria.basal()
    substituted = agent.substitute_trayectoria(basal)
    if substituted.memory.entradas != agent.memory.entradas:
        return Result(Verdict.FAIL, Reason.INVARIANCE_VIOLATED,
                      "la sustitución de trayectoria alteró entradas: contrato roto", ())
    real_ok, real_why = agent._accept_rule(candidate_rule)
    basal_ok, basal_why = substituted._accept_rule(candidate_rule)
    if real_ok == basal_ok:
        return Result(Verdict.FAIL, None,
                      f"decisión invariante bajo sustitución de trayectoria "
                      f"(real={real_ok}/{real_why}; basal={basal_ok}/{basal_why})",
                      ())
    return Result(Verdict.PASS, None,
                  f"dependencia acreditada: real={real_ok}({real_why}); "
                  f"basal={basal_ok}({basal_why})", ())