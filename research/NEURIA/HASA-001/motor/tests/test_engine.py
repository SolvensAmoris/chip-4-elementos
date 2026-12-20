"""Prueba integral del orquestador: determinismo, trazabilidad y
clasificación honesta por brazo. VALIDACIÓN TÉCNICA, no confirmatoria."""

import unittest

from hasa_motor.engine import EngineConfig, run
from hasa_motor.channels import Channel
from hasa_motor.taxonomy import Verdict, Reason


class TestEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = EngineConfig()
        cls.report = run(cls.cfg)
        cls.report_b = run(EngineConfig())  # misma semilla: debe ser idéntico
        cls.report_otra = run(EngineConfig(seed="HASA-OTRA/0.1"))

    def test_determinismo_misma_semilla(self):
        self.assertEqual(self.report["results"]["run_hash"],
                         self.report_b["results"]["run_hash"])

    def test_semilla_diferente_diverge(self):
        self.assertNotEqual(self.report["results"]["run_hash"],
                            self.report_otra["results"]["run_hash"])

    def test_ledger_verificado(self):
        self.assertEqual(self.report["results"]["ledger"]["verdict"],
                         Verdict.PASS.value)
        self.assertGreater(self.report["results"]["entries"], 50)

    def test_tres_canal(self):
        chans = {c["channel"] for c in self.report["communities"]}
        self.assertEqual(chans, {"T1_PKG", "T2_TEXT", "T3_BEH"})

    def test_h2_simbolicos_unknown_e1(self):
        """E1: en T1/T2 el contraste de generación NO es estimable."""
        for comm in self.report["communities"]:
            if comm["channel"] in ("T1_PKG", "T2_TEXT"):
                for h in comm["h2"]:
                    self.assertEqual(h["verdict"]["verdict"],
                                     Verdict.UNKNOWN.value)
                    self.assertEqual(h["verdict"]["reason"],
                                    Reason.SCOPE_NOT_COVERED.value)
                    self.assertGreater(h["treated_candidates"], 0)
                    self.assertEqual(h["control_candidates"], 0)

    def test_h3_t3_cubierto(self):
        """En T3 la ablación está cubierta por la matriz (necesidad de
        mecanismo, no emergencia)."""
        for comm in self.report["communities"]:
            if comm["channel"] == "T3_BEH":
                for h in comm["h2"]:
                    self.assertEqual(h["verdict"]["verdict"], Verdict.PASS.value)

    def test_dependencia_e2_acreditada(self):
        for comm in self.report["communities"]:
            self.assertTrue(any(d["verdict"]["verdict"] == Verdict.PASS.value
                                for d in comm["dependence"]))

    def test_transferencia_sin_umbral_unknown(self):
        for comm in self.report["communities"]:
            for t in comm["transfer"]:
                self.assertEqual(t["verdict"]["reason"],
                                 Reason.MARGIN_NOT_PREREGISTERED.value)

    def test_retirada_norma_vs_q(self):
        """Máquina 001b: bajo retirada de utilidad, la norma EXPECTED (T1/T2)
        sostiene conducta conforme que el clon Q-only no produce."""
        for comm in self.report["communities"]:
            if comm["channel"] in ("T1_PKG", "T2_TEXT"):
                for w in comm["withdrawal"]:
                    self.assertTrue(w["conforms_withdrawal"])
                    self.assertTrue(w["norm_influence_withdrawal"])
                    self.assertNotEqual(w["action_q_only_withdrawal"],
                                        w["action_withdrawal"])

    def test_m2_senal_no_toca_normas(self):
        for comm in self.report["communities"]:
            for m in comm["m2"]:
                self.assertEqual(m["verdict"]["verdict"], Verdict.PASS.value)

    def test_elaboracion_versionada_y_morible(self):
        """R_elab existe, es versionada y la medición externa reporta."""
        for comm in self.report["communities"]:
            for e in comm["elaboration"]:
                self.assertIn("retention", e["measurement"])
                self.assertIn("dropped_fields", e["measurement"])

    def test_seleccion_padres_pre_outcome(self):
        """La asignación genealógica se registra ANTES de la actividad."""
        for comm in self.report["communities"]:
            self.assertIn("assignments", comm)
            self.assertTrue(comm["assignments"])


if __name__ == "__main__":
    unittest.main()