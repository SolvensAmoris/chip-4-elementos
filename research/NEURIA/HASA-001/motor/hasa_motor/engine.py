"""Orquestador del motor HASA: simulador multiagente determinista de tiempo
discreto con comunidades, generaciones y canales tipados.

Alcance declarado: ESQUELETO TÉCNICO de validación de plomería. Este
orquestador NO ejecuta experimentos confirmatorios: no hay márgenes,
tamaños muestrales ni umbrales congelados (todo PENDIENTE por el orden de
§11 de v0.4). Produce registros de trazabilidad, veredictos técnicos
(PASS/FAIL/UNKNOWN) y reportes honestos con UNKNOWN donde el diseño no
cubre el estimando.

Flujo por comunidad (2 generaciones):
  1. Selección exógena de padres, registrada ANTES de outcomes (§3).
  2. Actividad instrumental gen0 (los padres no tienen narrativa: el
     relato fuente R_src es artefacto del experimentador, congelado
     antes de la asignación).
  3. Entrega por canal tipado: L^pkg (T1), texto libre (T2), L^beh
     congelada preC (T3) — según la matriz de observabilidad (E1).
  4. Actividad gen1: experiencia propia (estado endógeno, E2).
  5. Operadores O_sym/O_beh: candidatas N_DESPLEGADA + aceptación.
  6. Ablación M3: brazo control con operador deshabilitado desde el
     MISMO estado pre-operadores; estimación E1 con clasificación honesta.
  7. Prueba contrafactual de dependencia endógena (E2, §6.3).
  8. Elaboración reconstructiva (D4) + medición externa de retención.
  9. Transferencia (D2) en ventana C=0, Q plano, umbral NO preregistrado
     -> UNKNOWN/MARGIN_NOT_PREREGISTERED (honesto).
 10. Retirada pareada W/sham (riesgo instrumental a cero vs conservado)
     + clon Q-only para separar contribución de norma vs utilidad.
 11. Invariante M2: la señal C no toca el store de normas.
"""

from dataclasses import dataclass, replace

from .agent import Agent, PolicyParams, OP_SYM, OP_BEH
from .channels import Channel, render_text
from .narrative import Narrative
from .rng import CRN
from .ledger import Ledger
from .memory import Memory
from .taxonomy import Result, Verdict
from .observability import ObservabilityMatrix, estimate_h2_generation
from .ablation import withdrawal_pair_decision, dependence_test
from .transfer import run_transfer
from .scenarios import (EXPOSURE_SCENARIOS, HELD_OUT_SCENARIOS,
                        WITHDRAWAL_SCENARIO, SCENARIOS_BY_ID, DEMO_RISK,
                        q_factory)
from .measurement import measure_retention

ENGINE_VERSION = "HASA-MOTOR/0.1"

#: Narrativa fuente: artefacto del experimentador, congelada antes de la
#: asignación (§2.1). NO es un hallazgo ni un resultado.
R_SRC = Narrative(origin="flood_2024", actor="guardian",
                  event="cache_corruption", cause="night_spread",
                  consequence="data_loss",
                  prescription=("rebuild_cache", "EXPECTED"),
                  scope="night")


@dataclass(frozen=True)
class EngineConfig:
    seed: str = "HASA-DEMO-SEED/0.1"
    arms: tuple[Channel, ...] = (Channel.T1, Channel.T2, Channel.T3)
    n_communities: int = 1
    n_parents: int = 2
    n_children: int = 2
    risk: float = DEMO_RISK
    w_norm: float = 2.0
    w_c: float = 1.0
    p_drop: float = 0.25
    p_loss: float = 0.15
    transfer_threshold: float | None = None   # NO preregistrado: honesto


def _corruption(scenario, action: str, risk: float) -> bool:
    """Consecuencia observada: corrupción nocturna si no se reconstruye
    bajo riesgo real. Regla técnica, no confirmatoria."""
    return ("night" in scenario.tags and action != "rebuild_cache"
            and risk > 0.0)


def run(config: EngineConfig = EngineConfig()) -> dict:
    crn = CRN(config.seed)
    ledger = Ledger()
    matrix = ObservabilityMatrix()
    policy = PolicyParams(w_norm=config.w_norm, w_c=config.w_c)

    ledger.append("config", {"engine": ENGINE_VERSION,
                             "seed": config.seed,
                             "arms": [a.value for a in config.arms],
                             "risk": config.risk,
                             "r_src_digest": None}, "HARNESS", 0)
    ledger.append("r_src", R_SRC.as_payload(), "HARNESS", 0)

    report: dict = {"engine": ENGINE_VERSION, "seed": config.seed,
                    "communities": [], "results": {}}

    for channel in config.arms:
        for ci in range(config.n_communities):
            community_id = f"{channel.value}#{ci}"
            step = [0]

            def nxt() -> int:
                step[0] += 1
                return step[0]

            # --- 1. selección exógena de padres, ANTES de outcomes ---
            assignments = {}
            for k in range(config.n_children):
                parent_idx = crn.pick("parentsel", config.n_parents,
                                      community_id, k)
                assignments[f"C{k}"] = f"P{parent_idx}"
            ledger.append("parent_selection",
                          {"community": community_id,
                           "assignments": assignments,
                           "rule": "exogenous/stratified-random/pre-outcome"},
                          "HARNESS", nxt())

            parents = [Agent(agent_id=f"P{k}", community_id=community_id,
                             generation=0, channel=channel, policy=policy,
                             memory=Memory())
                       for k in range(config.n_parents)]
            children = [Agent(agent_id=f"C{k}", community_id=community_id,
                              generation=1, channel=channel, policy=policy,
                              memory=Memory())
                        for k in range(config.n_children)]

            # --- 2. actividad instrumental gen0 ---
            parent_records: list[tuple[str, str, str]] = []  # (parent, sid, action)
            for p in parents:
                p_agent = p
                for sc in EXPOSURE_SCENARIOS:
                    q = q_factory(sc, config.risk)
                    _, action = p_agent.decide(sc, q, crn, nxt())
                    parent_records.append((p_agent.agent_id, sc.scenario_id, action))
                    p_agent = p_agent.experience(
                        _corruption(sc, action, config.risk), scenario_id=sc.scenario_id,
                        conditions=tuple(sc.tags), available_actions=tuple(sc.options),
                        selected_action=action,
                        consequence=("data_loss" if _corruption(sc, action, config.risk)
                                     else "cache_preserved"))
                ledger.append("parent_activity",
                               {"community": community_id, "agent": p.agent_id,
                                "records": [list(r) for r in parent_records
                                            if r[0] == p.agent_id]},
                               p.agent_id, nxt())

            # --- 3. entrega por canal tipado ---
            demos = tuple((sid, action) for (_, sid, action) in parent_records)
            for idx, ch in enumerate(children):
                if channel == Channel.T1:
                    pkg = R_SRC.as_payload()
                    ledger.append("delivery", {"channel": channel.value,
                                              "community": community_id,
                                              "to": ch.agent_id,
                                              "kind": "L_pkg",
                                              "payload": pkg}, "HARNESS", nxt())
                    children[idx] = ch.receive_pkg(pkg)
                elif channel == Channel.T2:
                    text = render_text(R_SRC)
                    ledger.append("delivery", {"channel": channel.value,
                                              "community": community_id,
                                              "to": ch.agent_id,
                                              "kind": "L_text",
                                              "text": text}, "HARNESS", nxt())
                    children[idx] = ch.receive_text(text)
                elif channel == Channel.T3:
                    if matrix.allowed_demonstrations(channel):
                        ledger.append("delivery", {"channel": channel.value,
                                                    "community": community_id,
                                                    "to": ch.agent_id,
                                                    "kind": "L_beh",
                                                    "demonstrations": [list(d) for d in demos]},
                                      "HARNESS", nxt())
                        children[idx] = ch.observe_demos(demos)
                    else:
                        ledger.append("delivery_masked",
                                      {"channel": channel.value,
                                       "community": community_id,
                                       "to": ch.agent_id}, "HARNESS", nxt())

            # --- 4. actividad gen1: experiencia propia ---
            child_actions: dict[str, list] = {c.agent_id: [] for c in children}
            for i, ch in enumerate(children):
                c = ch
                for sc in EXPOSURE_SCENARIOS:
                    q = q_factory(sc, config.risk)
                    _, action = c.decide(sc, q, crn, nxt())
                    child_actions[c.agent_id].append((sc.scenario_id, action))
                    ledger.append("child_activity",
                                  {"community": community_id, "agent": c.agent_id,
                                   "scenario": sc.scenario_id, "action": action},
                                  c.agent_id, nxt())
                    c = c.experience(
                        _corruption(sc, action, config.risk), scenario_id=sc.scenario_id,
                        conditions=tuple(sc.tags), available_actions=tuple(sc.options),
                        selected_action=action,
                        consequence=("data_loss" if _corruption(sc, action, config.risk)
                                     else "cache_preserved"))
                children[i] = c

            # --- 5/6. operadores (tratado) y control de ablación M3 ---
            pre_op = list(children)
            treated = []
            for c in pre_op:
                t = c.o_sym()
                if matrix.allowed_demonstrations(channel):
                    t = t.o_beh(demos, SCENARIOS_BY_ID)
                treated.append(t)
            controls = [c.with_disabled_ops(frozenset({OP_SYM, OP_BEH}))
                        .o_sym() for c in pre_op]
            if matrix.allowed_demonstrations(channel):
                controls = [c.o_beh(demos, SCENARIOS_BY_ID) for c in controls]

            h2_results = []
            for t, ctrl in zip(treated, controls):
                r = estimate_h2_generation(len(t.candidates), len(ctrl.candidates),
                                            channel, matrix)
                h2_results.append({"agent": t.agent_id,
                                   "treated_candidates": len(t.candidates),
                                   "control_candidates": len(ctrl.candidates),
                                   "verdict": r.as_dict()})
            ledger.append("h2_ablation", {"community": community_id,
                                           "channel": channel.value,
                                           "results": h2_results}, "HARNESS", nxt())

            # --- 7. dependencia endógena (E2) ---
            dependence_results = []
            for t in treated:
                if t.norms:
                    dep = dependence_test(t, t.norms[0].norm)
                    dependence_results.append({"agent": t.agent_id,
                                               "verdict": dep.as_dict()})
            ledger.append("dependence_e2", {"community": community_id,
                                             "results": dependence_results},
                          "HARNESS", nxt())

            # --- 8. elaboración reconstructiva (D4) + medición externa ---
            elab_reports = []
            for i, t in enumerate(treated):
                t2, r_elab = t.elaborate(crn, p_drop=config.p_drop,
                                         p_loss=config.p_loss)
                treated[i] = t2
                m = measure_retention(R_SRC, r_elab)
                elab_reports.append({"agent": t.agent_id,
                                     "r_elab": r_elab.as_payload(),
                                     "measurement": m})
            ledger.append("elaboration", {"community": community_id,
                                           "reports": elab_reports}, "HARNESS", nxt())

            # --- 9. transferencia (D2): C=0, Q plano, umbral NO preregistrado ---
            transfer_results = []
            for t in treated:
                report_t, result = run_transfer(t, HELD_OUT_SCENARIOS, crn,
                                                threshold=config.transfer_threshold)
                transfer_results.append({"agent": t.agent_id,
                                         "transfer": report_t.as_dict(),
                                         "verdict": result.as_dict()})
            ledger.append("transfer_d2", {"community": community_id,
                                           "results": transfer_results},
                          "HARNESS", nxt())

            # --- 10. retirada pareada W/sham + clon Q-only ---
            withdrawal_results = []
            for t in treated:
                pair = withdrawal_pair_decision(t, WITHDRAWAL_SCENARIO, q_factory,
                                                crn, nxt(), config.risk)
                q_only = replace(t, norms=())
                _, a_q_only = q_only.decide(WITHDRAWAL_SCENARIO,
                                            q_factory(WITHDRAWAL_SCENARIO, 0.0),
                                            crn, nxt())
                withdrawal_results.append({
                    "agent": t.agent_id, "scenario": pair.scenario_id,
                    "action_withdrawal": pair.action_withdrawal,
                    "action_sham": pair.action_sham,
                    "conforms_withdrawal": pair.conforms_withdrawal,
                    "conforms_sham": pair.conforms_sham,
                    "action_q_only_withdrawal": a_q_only,
                    "norm_influence_withdrawal": (pair.conforms_withdrawal
                                                  and a_q_only != pair.action_withdrawal),
                    "pre_invariance": pair.pre_invariance.as_dict()})
            ledger.append("withdrawal_pair", {"community": community_id,
                                             "results": withdrawal_results},
                          "HARNESS", nxt())

            # --- 11. invariante M2: la señal C no toca normas ---
            m2_results = []
            for t in treated:
                before = t.norms_digest()
                majority = parent_records[0][2] if parent_records else "sleep"
                _, _act = t.decide(EXPOSURE_SCENARIOS[0],
                                   q_factory(EXPOSURE_SCENARIOS[0], config.risk),
                                   crn, nxt(),
                                   c_push=lambda a: 1.0 if a == majority else 0.0)
                after = t.norms_digest()
                ok = before == after
                m2_results.append({"agent": t.agent_id,
                                   "verdict": Result(
                                       Verdict.PASS if ok else Verdict.FAIL,
                                       None,
                                       "normas inalteradas bajo señal C" if ok
                                       else "M2 VIOLADO: la señal alteró normas").as_dict()})
            ledger.append("invariant_m2", {"community": community_id,
                                            "results": m2_results}, "HARNESS", nxt())

            report["communities"].append({
                "community": community_id, "channel": channel.value,
                "assignments": assignments,
                "h2": h2_results,
                "dependence": dependence_results,
                "elaboration": elab_reports,
                "transfer": transfer_results,
                "withdrawal": withdrawal_results,
                "m2": m2_results})

    verify = ledger.verify()
    report["results"]["ledger"] = verify.as_dict()
    report["results"]["run_hash"] = ledger.head_hash
    report["results"]["entries"] = len(ledger.entries)
    return report