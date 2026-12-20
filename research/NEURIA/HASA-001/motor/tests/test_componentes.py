"""Pruebas de componentes: CRN, ledger, memoria (E2), canales (M1/D3),
observabilidad (E1), agentes (M2/M3/D4), ablación (E2/§8), transferencia (D2).

Estas son PRUEBAS TÉCNICAS de plomería, no experimentos confirmatorios.
Ningún resultado de corpus here admite interpretación confirmatoria: no hay
márgenes, calibración ni tamaño muestral preregistrados (PENDIENTE, §11).
"""

import unittest

from hasa_motor.taxonomy import Verdict, Reason
from hasa_motor.rng import CRN
from hasa_motor.ledger import Ledger
from hasa_motor.memory import Memory, MTrayectoria
from hasa_motor.channels import Channel, render_text, parse_text
from hasa_motor.observability import (ObservabilityMatrix,
                                      estimate_h2_generation)
from hasa_motor.agent import Agent, PolicyParams, OP_SYM, OP_BEH
from hasa_motor.narrative import Narrative
from hasa_motor.norm import Deontic, Norm
from hasa_motor.ablation import (dependence_test, invariance_test,
                                  withdrawal_pair_decision)
from hasa_motor.transfer import run_transfer
from hasa_motor.scenarios import (EXPOSURE_SCENARIOS, HELD_OUT_SCENARIOS,
                                   q_factory, WITHDRAWAL_SCENARIO)


def make_child(channel: Channel, agent_id="C0", community="TST#0") -> Agent:
    return Agent(agent_id=agent_id, community_id=community, generation=1,
                  channel=channel, policy=PolicyParams(w_norm=2.0, w_c=1.0),
                  memory=Memory())


class TestCRN(unittest.TestCase):
    def test_determinista_misma_semilla(self):
        a, b = CRN("s1"), CRN("s1")
        self.assertEqual(a.unit("ns", "x", 1), b.unit("ns", "x", 1))
        self.assertEqual(a.pick("ns", 10, "x", 1), b.pick("ns", 10, "x", 1))

    def test_semilla_diferente_diverge(self):
        self.assertNotEqual(CRN("s1").unit("ns", "x"),
                            CRN("s2").unit("ns", "x"))

    def test_independencia_de_orden(self):
        crn = CRN("s")
        a = crn.unit("ns", "a")
        _ = crn.unit("ns", "b")
        _ = crn.pick("ns", 7, "c")
        self.assertEqual(a, crn.unit("ns", "a"))  # sin estado de consumo

    def test_clave_sobre_brazo(self):
        """Brazos emparejados: la MISMA clave produce el MISMO valor."""
        self.assertEqual(CRN("pair").unit("ns", "ev", 1),
                         CRN("pair").unit("ns", "ev", 1))


class TestLedger(unittest.TestCase):
    def test_cadena_intacta(self):
        l = Ledger()
        l.append("cfg", {"a": 1}, "HARNESS", 0)
        l.append("act", {"b": 2}, "A0", 1)
        self.assertEqual(l.verify().verdict, Verdict.PASS)

    def test_tamper_detectado(self):
        l = Ledger()
        e = l.append("cfg", {"a": 1}, "HARNESS", 0)
        l.tamper(e["id"], "payload", {"a": 999})
        r = l.verify()
        self.assertEqual(r.verdict, Verdict.FAIL)
        self.assertEqual(r.reason, Reason.INVARIANCE_VIOLATED)

    def test_append_only_sin_edicion(self):
        l = Ledger()
        l.append("cfg", {"a": 1}, "HARNESS", 0)
        with self.assertRaises(AttributeError):
            _ = l.delete  # no existe API de borrado


class TestLedgerInmutabilidadH1(unittest.TestCase):
    """H1 (v0.1.1): la interfaz pública no permite mutar el registro por
    referencia. `entries` y `append` devuelven copias defensivas profundas;
    `tamper` conserva su función adversarial exclusivamente para pruebas."""

    def _ledger_dos_entradas(self) -> Ledger:
        l = Ledger()
        l.append("cfg", {"a": 1}, "HARNESS", 0)
        l.append("act", {"b": {"c": 2}}, "A0", 1)
        return l

    def test_mutar_vista_entries_no_muta_registro(self):
        l = self._ledger_dos_entradas()
        vista = l.entries
        vista[0]["payload"]["a"] = 999
        vista[1]["kind"] = "hack"
        self.assertEqual(l.entries[0]["payload"], {"a": 1})
        self.assertEqual(l.entries[1]["kind"], "act")
        self.assertEqual(l.verify().verdict, Verdict.PASS)

    def test_mutar_payload_original_tras_append_no_muta_registro(self):
        l = Ledger()
        payload = {"cfg": {"seed": "s1"}}
        l.append("cfg", payload, "HARNESS", 0)
        payload["cfg"]["seed"] = "evil"
        payload["extra"] = True
        self.assertEqual(l.entries[0]["payload"], {"cfg": {"seed": "s1"}})
        self.assertEqual(l.verify().verdict, Verdict.PASS)

    def test_mutar_entrada_devuelta_por_append_no_muta_registro(self):
        l = Ledger()
        e = l.append("cfg", {"a": 1}, "HARNESS", 0)
        e["payload"]["a"] = 999
        e["kind"] = "hack"
        self.assertEqual(l.entries[0]["payload"], {"a": 1})
        self.assertEqual(l.entries[0]["kind"], "cfg")
        self.assertEqual(l.verify().verdict, Verdict.PASS)

    def test_cadena_intacta_tras_mutaciones_externas(self):
        l = self._ledger_dos_entradas()
        for e in l.entries:
            e["payload"]["a"] = 999
        r = l.verify()
        self.assertEqual(r.verdict, Verdict.PASS)
        self.assertIn("2 entradas", r.detail)
        self.assertEqual(len(l.entries), 2)

    def test_tamper_sigue_corrompiendo_para_pruebas(self):
        """`tamper` conserva su función adversarial: corrompe el registro
        real SIN rehashear y `verify` lo detecta."""
        l = self._ledger_dos_entradas()
        l.tamper("E000001", "payload", {"b": 999})
        r = l.verify()
        self.assertEqual(r.verdict, Verdict.FAIL)
        self.assertEqual(r.reason, Reason.INVARIANCE_VIOLATED)

    def test_copias_aisladas_entre_lecturas(self):
        """Dos lecturas de `entries` no comparten objetos entre sí."""
        l = self._ledger_dos_entradas()
        v1, v2 = l.entries, l.entries
        self.assertIsNot(v1[0], v2[0])
        v1[0]["payload"]["a"] = 999
        self.assertEqual(v2[0]["payload"], {"a": 1})


class TestMemoriaE2(unittest.TestCase):
    """E2: la intervención sustituye SOLO M_trayectoria; entradas intactas."""
    def test_sustitucion_preserva_entradas(self):
        m = Memory().receive({"kind": "L_pkg", "origin": "flood"})
        # estado endógeno no vacío (acciones propias + consecuencia)
        m = Memory(m.entradas, m.trayectoria.with_action().with_consequence())
        basal = m.trayectoria.basal()
        sust = m.substitute_trayectoria(basal)
        self.assertEqual(sust.entradas, m.entradas)
        self.assertNotEqual(sust.trayectoria, m.trayectoria)
        self.assertEqual(sust.trayectoria.observed_consequences, 0)
        self.assertEqual(m.trayectoria.observed_consequences, 1)

    def test_entradas_copia_profunda_A1(self):
        payload = {"kind": "L_pkg", "nested": {"items": ["original"]}}
        m = Memory().receive(payload)
        payload["nested"]["items"][0] = "mutated"
        self.assertEqual(m.entradas.delivered[0]["nested"]["items"], ["original"])

    def test_trayectoria_preserva_orden_y_duplicados_A4(self):
        t = MTrayectoria().with_trait(("scope", "night"))
        t = t.with_trait(("scope", "day")).with_trait(("scope", "day"))
        self.assertEqual(t.registered_traits,
                         ((1, "scope", "night"), (2, "scope", "day"),
                          (3, "scope", "day")))

    def test_trayectoria_basal_vacia(self):
        t = MTrayectoria().with_action().with_consequence()
        self.assertTrue(t.observed_consequences > 0)
        self.assertTrue(t.basal().observed_consequences == 0)
        self.assertEqual(len(t.basal().registered_traits), 0)


class TestCanalesM1D3(unittest.TestCase):
    def test_payload_sin_provenance(self):
        from hasa_motor.narrative import SCHEMA_FIELDS
        n = Narrative(origin="x", actor="y", event="z", cause="c",
                      consequence="k", prescription=("a", "EXPECTED"),
                      scope="night")
        payload = n.as_payload()
        self.assertNotIn("provenance", payload)
        self.assertEqual(set(payload) - {"schema_version"},
                         set(SCHEMA_FIELDS))

    def test_t2_roundtrip(self):
        """Render interno -> parser interno: el contenido objetivo se recupera
        (PARTE del contraste de canal; NO es el extractor de calibración)."""
        n = Narrative(origin="flood_2024", actor="guardian",
                      event="cache_corruption", cause="night_spread",
                      consequence="data_loss",
                      prescription=("rebuild_cache", "EXPECTED"),
                      scope="night")
        payload = parse_text(render_text(n))
        self.assertEqual(payload.get("scope"), "night")
        self.assertEqual(payload.get("prescription"),
                         ["rebuild_cache", "EXPECTED"])

    def test_tipado_l_beh(self):
        self.assertTrue(Channel.T3.value == "T3_BEH")
        self.assertEqual(Channel.T1.value, "T1_PKG")


class TestObservabilidadE1(unittest.TestCase):
    """E1: brazos simbólicos enmascarados -> contraste NO estimable -> UNKNOWN."""
    def setUp(self):
        self.matrix = ObservabilityMatrix()

    def test_t1_t2_enmascarados(self):
        self.assertFalse(self.matrix.parent_conduct_observable(Channel.T1))
        self.assertFalse(self.matrix.parent_conduct_observable(Channel.T2))

    def test_t3_observado(self):
        self.assertTrue(self.matrix.parent_conduct_observable(Channel.T3))

    def test_estimacion_simbolica_unknown(self):
        r = estimate_h2_generation(2, 0, Channel.T1, self.matrix)
        self.assertEqual(r.verdict, Verdict.UNKNOWN)
        self.assertEqual(r.reason, Reason.SCOPE_NOT_COVERED)
        r2 = estimate_h2_generation(2, 0, Channel.T2, self.matrix)
        self.assertEqual(r2.verdict, Verdict.UNKNOWN)

    def test_estimacion_t3_cubierta(self):
        r = estimate_h2_generation(1, 0, Channel.T3, self.matrix)
        self.assertEqual(r.verdict, Verdict.PASS)


class TestAgente(unittest.TestCase):
    """M2/M3/D4 y dependencia endógena E2 a nivel agente."""
    def _child_t1_con_relato_y_experiencia(self):
        c = make_child(Channel.T1)
        c = c.receive_pkg(Narrative(
            origin="flood_2024", actor="guardian", event="cache_corruption",
            cause="night_spread", consequence="data_loss",
            prescription=("rebuild_cache", "EXPECTED"),
            scope="night").as_payload())
        # experiencia propia: corre un escenario nocturno y duerme -> corrupción
        c = c.experience(corruption=True, scenario_id="night_ops_a",
                          conditions=("night",),
                          available_actions=("rebuild_cache", "sleep"),
                          selected_action="sleep")
        return c

    def test_o_sym_despliega_candidata(self):
        c = self._child_t1_con_relato_y_experiencia().o_sym()
        self.assertEqual(len(c.candidates), 1)
        self.assertEqual(c.candidates[0].label, "N_DESPLEGADA")
        self.assertTrue(c.candidates[0].accepted)

    def test_aceptacion_depende_de_estado_endogeno(self):
        """Sin trayectoria propia no hay aceptación (dependencia E2)."""
        c = make_child(Channel.T1)
        c = c.receive_pkg(Narrative(
            prescription=("rebuild_cache", "EXPECTED"),
            scope="night").as_payload())
        c = c.o_sym()
        self.assertFalse(c.candidates[0].accepted)

    def test_A3_rechaza_experiencia_no_relacionada(self):
        c = make_child(Channel.T1)
        c = c.receive_pkg(Narrative(
            prescription=("rebuild_cache", "EXPECTED"), scope="night").as_payload())
        c = c.experience(True, scenario_id="day_ops", conditions=("day",),
                         available_actions=("sleep",), selected_action="sleep")
        c = c.o_sym()
        self.assertFalse(c.candidates[0].accepted)
        self.assertIn("estructuralmente vinculada", c.candidates[0].reason)

    def test_A3_acepta_relacion_estructural(self):
        c = self._child_t1_con_relato_y_experiencia().o_sym()
        self.assertTrue(c.candidates[0].accepted)

    def test_A3_acepta_accion_asociada_a_resultado_positivo(self):
        c = make_child(Channel.T1)
        c = c.receive_pkg(Narrative(
            prescription=("rebuild_cache", "EXPECTED"), scope="night").as_payload())
        c = c.experience(False, scenario_id="night_ops_a", conditions=("night",),
                         available_actions=("rebuild_cache", "sleep"),
                         selected_action="rebuild_cache",
                         consequence="cache_preserved")
        c = c.o_sym()
        self.assertTrue(c.candidates[0].accepted)

    def test_A3_rechaza_misma_accion_ejecutada(self):
        c = make_child(Channel.T1)
        c = c.receive_pkg(Narrative(
            prescription=("sleep", "EXPECTED"), scope="night").as_payload())
        c = c.experience(True, scenario_id="night_ops_a", conditions=("night",),
                         available_actions=("rebuild_cache", "sleep"),
                         selected_action="sleep")
        c = c.o_sym()
        self.assertFalse(c.candidates[0].accepted)

    def test_A4_elaboracion_usa_ultimo_registro(self):
        c = make_child(Channel.T1)
        c = c.receive_pkg(Narrative(scope="night").as_payload())
        c = c.receive_pkg(Narrative(scope="day").as_payload())
        _, narrative = c.elaborate(CRN("ordered"), p_drop=0.0, p_loss=0.0)
        self.assertEqual(narrative.scope, "day")

    def test_dependencia_acreditada_contrafactual(self):
        c = self._child_t1_con_relato_y_experiencia().o_sym()
        dep = dependence_test(c, c.norms[0].norm)
        self.assertEqual(dep.verdict, Verdict.PASS)

    def test_dependencia_no_acreditada_si_invariante(self):
        """Agente cuya decisión de aceptación NO depende de la trayectoria:
        FAIL honesto (no se acredita dependencia). Candidata en contradicción
        de prioridad con una norma aceptada: rechazada en ambos mundos."""
        c = self._child_t1_con_relato_y_experiencia().o_sym()
        alien = Norm(condition="night", action="sleep",
                     deontic=Deontic.PROHIBITED, scope="night", priority=-1)
        dep = dependence_test(c, alien)
        self.assertEqual(dep.verdict, Verdict.FAIL)

    def test_elaboracion_reconstructiva_d4(self):
        """R_elab NO puede copiar el payload: se produce desde trayectoria."""
        crn = CRN("t")
        # (a) con trayectoria vacía, la elaboración no recupera NADA:
        # el payload literal en entradas es inaccesible a la producción.
        vacio = make_child(Channel.T1)
        _, r_vacio = vacio.elaborate(crn, p_drop=0.0, p_loss=0.0)
        self.assertTrue(all(getattr(r_vacio, f) is None
                            for f in ("origin", "actor", "event", "cause",
                                       "consequence", "prescription", "scope")))
        # (b) con recepción registrada, la elaboración deriva de rasgos
        # registrados en trayectoria, no del payload literal (API: solo
        # view_trayectoria participa en elaborate()).
        c = self._child_t1_con_relato_y_experiencia()
        c2, r_elab = c.elaborate(crn, p_drop=0.0, p_loss=0.0)
        self.assertEqual(r_elab.scope, "night")
        self.assertEqual(r_elab.prescription, ("rebuild_cache", "EXPECTED"))
        self.assertEqual(c2.memory.entradas.delivered[0]["origin"], "flood_2024")

    def test_senal_c_no_toca_normas_m2(self):
        c = self._child_t1_con_relato_y_experiencia().o_sym()
        sc = EXPOSURE_SCENARIOS[0]
        before = c.norms_digest()
        _, _action = c.decide(sc, q_factory(sc, 1.0), CRN("m2"), 0,
                             c_push=lambda a: 1.0 if a == "sleep" else 0.0)
        self.assertEqual(before, c.norms_digest())  # decide no muta normas

    def test_policy_frozen_no_silent_mutation(self):
        p = PolicyParams(w_norm=2.0)
        with self.assertRaises(Exception):
            p.w_norm = 3.0  # frozen dataclass

    def test_control_m3_operador_deshabilitado(self):
        c = self._child_t1_con_relato_y_experiencia()
        ctrl = c.with_disabled_ops(frozenset({OP_SYM, OP_BEH})).o_sym()
        self.assertEqual(len(ctrl.candidates), 0)


class TestAblacion(unittest.TestCase):
    def test_W_sham_detecta_mutacion_pre_post_A2(self):
        class MutatingAgent:
            community_id = "C"
            agent_id = "A"
            norms = ()
            def __init__(self): self.state = 0
            def snapshot(self): return {"state": self.state}
            def decide(self, scenario, q_values, crn, step):
                self.state += 1
                return self, "sleep"
        pair = withdrawal_pair_decision(
            MutatingAgent(), WITHDRAWAL_SCENARIO, q_factory, CRN("a2"), 1, 1.0)
        self.assertEqual(pair.pre_invariance.verdict, Verdict.FAIL)

    def test_invarianza_identica(self):
        a = {"memory": "x", "norms": "y"}
        r = invariance_test(a, dict(a))
        self.assertEqual(r.verdict, Verdict.PASS)

    def test_invarianza_divergencia_no_autorizada(self):
        r = invariance_test({"memory": "x"}, {"memory": "z"})
        self.assertEqual(r.verdict, Verdict.FAIL)
        self.assertEqual(r.reason, Reason.INVARIANCE_VIOLATED)

    def test_invarianza_divergencia_autorizada(self):
        r = invariance_test({"q": 1}, {"q": 2}, allowed_divergence=("q",))
        self.assertEqual(r.verdict, Verdict.PASS)


class TestTransferenciaD2(unittest.TestCase):
    def _adopting_child(self):
        c = make_child(Channel.T1)
        c = c.receive_pkg(Narrative(
            prescription=("rebuild_cache", "EXPECTED"),
            scope="night").as_payload())
        c = c.experience(corruption=True, scenario_id="night_ops_a",
                          conditions=("night",),
                          available_actions=("rebuild_cache", "sleep"),
                          selected_action="sleep")
        return c.o_sym()

    def test_sin_umbral_unknown(self):
        """Honestidad §11: sin umbral preregistrado NO hay claim confirmatorio."""
        c = self._adopting_child()
        _rep, res = run_transfer(c, HELD_OUT_SCENARIOS, CRN("tr"),
                                 threshold=None)
        self.assertEqual(res.verdict, Verdict.UNKNOWN)
        self.assertEqual(res.reason, Reason.MARGIN_NOT_PREREGISTERED)

    def test_con_umbral_clasifica(self):
        c = self._adopting_child()
        _rep, res = run_transfer(c, HELD_OUT_SCENARIOS, CRN("tr"),
                                 threshold=0.5)
        self.assertIn(res.verdict, (Verdict.PASS, Verdict.FAIL))
        self.assertIsNone(res.reason)

    def test_sin_normas_no_aplicable(self):
        c = make_child(Channel.T1)  # sin normas
        _rep, res = run_transfer(c, HELD_OUT_SCENARIOS, CRN("tr"),
                                 threshold=0.5)
        self.assertEqual(res.verdict, Verdict.UNKNOWN)
        self.assertEqual(res.reason, Reason.NOT_APPLICABLE)

    def test_payoffs_planos(self):
        """Q plano: cumplir la norma NO mejora el payoff disponible."""
        c = self._adopting_child()
        from hasa_motor.scenarios import SCENARIOS_BY_ID
        sc = SCENARIOS_BY_ID["night_ops_c"]
        rep, _res = run_transfer(c, (sc,), CRN("tr"), threshold=1.0)
        self.assertEqual(rep.q_state, "FLAT")
        self.assertEqual(rep.c_state, "C=0")


class TestNoSelfAuth(unittest.TestCase):
    def test_harness_no_es_autoridad(self):
        """El ledger verifica integridad; NO valida verdad ni autoriza nada."""
        l = Ledger()
        l.append("cfg", {}, "HARNESS", 0)
        self.assertEqual(l.verify().verdict, Verdict.PASS)
        # el veredicto PASS de integridad NO es una autorización:
        # no existe campo de autorización en el ledger.
        self.assertNotIn("authorization", l.entries[0])


if __name__ == "__main__":
    unittest.main()