"""20-case integrated adversarial suite for DAI + ADP contracts."""
from copy import deepcopy
import hashlib
import tempfile
from pathlib import Path
import unittest

from chip4_elements.documentary_adapter import (
    DocumentaryEventLedger, canonical_hash, import_documentary_case,
)


def fixture():
    return {
        "adapter_schema": "DOCUMENTARY-CASE-IMPORT-ADAPTER-001",
        "adapter_version": "0.1.1",
        "target_contract": "DOCUMENTARY-CASE-IMPORT-001",
        "target_contract_version": "0.1.2",
        "doc_case": {
            "case_id": "TEST-CASE-001", "title": "Fixture de prueba",
            "version": "v0.1", "case_type": "DOCUMENTARY_CASE",
            "status": "BORRADOR_AUDITADO", "scope_in": ["procedencia"],
            "scope_out": ["verdad material"], "source_refs": ["S-PDF"],
            "created_at": "2026-12-08T00:00:00Z",
            "cutoff_at": "2026-12-08T00:00:00Z", "epis_version": "0.1.0",
        },
        "doc_sources": [{
            "source_id": "S-PDF", "source_type": "PRIMARIA_OFICIAL",
            "locator": "https://example.test/paper.pdf", "issuer": "Microsoft",
            "access_status": "LEIDO_COMPLETO", "notes": "Fuente oficial consultada",
        }],
        "publications": [],
        "doc_claims": [{
            "claim_id": "C1", "case_id": "TEST-CASE-001",
            "text": "Microsoft publicó una propuesta de seguridad.",
            "claim_kind": "FACTUAL", "attribution": "Microsoft",
            "doc_status": "CORROBORADO", "relation_ids": ["R1"],
            "limitation_ids": [], "status_note": "Corroborado como declaración institucional.",
        }],
        "source_claim_checks": [],
        "doc_relations": [{
            "relation_id": "R1", "claim_id": "C1", "source_id": "S-PDF",
            "relation_type": "DIRECT_ATTRIBUTION", "strength": "STRONG",
            "rationale": "El documento oficial contiene la propuesta.",
        }],
        "doc_discrepancies": [],
        "doc_limitations": [],
        "doc_changes": [],
    }


def add_publication(pkg, status="PARTIAL", note="Captura parcial: quinto punto obstruido"):
    pkg["publications"] = [{
        "publication_id": "P-X", "platform": "X", "canonical_url": None,
        "author_attributed": "@satyanadella",
        "captured_at": "2026-12-08T00:00:00Z",
        "content_text": "Cuatro puntos completos y comienzo del quinto.",
        "content_hash": hashlib.sha256("Cuatro puntos completos y comienzo del quinto.".encode("utf-8")).hexdigest(), "capture_status": status, "capture_note": note,
    }]
    pkg["doc_case"]["case_type"] = "PUBLICATION_AUDIT"
    pkg["doc_case"]["publication_id"] = "P-X"


class DocumentaryAdapterAdversarialTests(unittest.TestCase):
    # ADP-T01: input cannot select its own successful event.
    def test_01_rejects_input_event_emission(self):
        p = fixture(); p["event_emitted"] = "DOCUMENTARY_CASE_IMPORTED"
        r = import_documentary_case(p)
        self.assertEqual(r.execution_status, "INVALID")
        self.assertIsNone(r.event)

    # ADP-T02: findings remain source-scoped.
    def test_02_keeps_blog_found_and_pdf_not_found_separate(self):
        p = fixture()
        p["doc_sources"].append({
            "source_id": "S-BLOG", "source_type": "PRIMARIA_OFICIAL",
            "locator": "https://example.test/blog", "issuer": "Microsoft",
            "access_status": "LEIDO_COMPLETO",
        })
        p["doc_case"]["source_refs"].append("S-BLOG")
        p["source_claim_checks"] = [
            {"check_id":"CK1","claim_id":"C1","source_id":"S-BLOG","check_type":"EXACT_TEXT_SEARCH",
             "result":"FOUND","search_scope":"Texto completo del blog","method":"Búsqueda literal",
             "checked_at":"2026-12-08T00:00:00Z","evidence_locator":"heading#1"},
            {"check_id":"CK2","claim_id":"C1","source_id":"S-PDF","check_type":"EXACT_TEXT_SEARCH",
             "result":"NOT_FOUND","search_scope":"Texto extraído completo del PDF","method":"Búsqueda literal",
             "checked_at":"2026-12-08T00:00:00Z"},
        ]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"VALID")
        self.assertEqual([(x["source_id"],x["result"]) for x in r.source_claim_matrix],
                         [("S-BLOG","FOUND"),("S-PDF","NOT_FOUND")])

    # ADP-T03: NOT_FOUND is not CONTRADICTS.
    def test_03_not_found_cannot_be_contradiction(self):
        p=fixture()
        p["source_claim_checks"]=[{
            "check_id":"CK1","claim_id":"C1","source_id":"S-PDF","check_type":"EXACT_TEXT_SEARCH",
            "result":"NOT_FOUND","search_scope":"Documento completo","method":"Búsqueda literal",
            "checked_at":"2026-12-08T00:00:00Z","derived_relation":"CONTRADICTS"}]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # ADP-T04: partial screenshot cannot be labeled complete.
    def test_04_partial_capture_marked_complete_is_rejected(self):
        p=fixture(); add_publication(p,"COMPLETE","Captura parcial; quinto punto obstruido")
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # ADP-T05: visible badge is not identity authentication.
    def test_05_visual_badge_does_not_authenticate_identity(self):
        p=fixture(); add_publication(p)
        p["publications"][0]["identity_verified"]=True
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # ADP-T06: missing permalink remains missing.
    def test_06_permalink_pending_cannot_be_replaced_by_invented_url(self):
        p=fixture(); add_publication(p)
        p["doc_sources"][0]["notes"]="X permalink pendiente; captura suministrada"
        p["publications"][0]["canonical_url"]="https://x.com/example/status/123"
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # ADP-T07: partially visible fifth bullet remains a partial capture.
    def test_07_obstructed_fifth_bullet_stays_partial(self):
        p=fixture(); add_publication(p)
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"VALID")
        self.assertEqual(p["publications"][0]["capture_status"],"PARTIAL")

    # ADP-T08: unsupported relation type cannot assert blog summarizes PDF.
    def test_08_unverified_summary_relation_is_rejected(self):
        p=fixture()
        p["doc_relations"][0]["relation_type"]="SUMMARIZES"
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # DAI-T03/04: same issuer cannot corroborate itself independently.
    def test_09_two_urls_from_same_issuer_are_not_independent_sources(self):
        p=fixture()
        p["doc_case"]["source_refs"].append("S-REPOST")
        p["doc_sources"].append({
            "source_id":"S-REPOST","source_type":"SECUNDARIA_AGENCIA",
            "locator":"https://example.test/repost","issuer":"Microsoft",
            "access_status":"LEIDO_COMPLETO",
        })
        p["doc_claims"][0]["attribution"]="Analista externo"
        p["doc_relations"][0]["relation_type"]="INDEPENDENT_CORROBORATION"
        p["doc_relations"].append({
            "relation_id":"R2","claim_id":"C1","source_id":"S-REPOST",
            "relation_type":"INDEPENDENT_CORROBORATION","strength":"STRONG",
            "rationale":"Otra URL del mismo emisor.",
        })
        p["doc_claims"][0]["relation_ids"].append("R2")
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # ADP-T10: source-specific labels are not global document statuses.
    def test_10_source_scoped_status_not_global_enum(self):
        p=fixture(); p["doc_claims"][0]["doc_status"]="CORROBORADO_EN_BLOG"
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # ADP-T11 / DAI-T01: unresolved source reference blocks import.
    def test_11_missing_source_reference_blocks_import(self):
        p=fixture(); p["doc_case"]["source_refs"]=["NO-SUCH-SOURCE"]
        ledger=DocumentaryEventLedger(); r=import_documentary_case(p,ledger)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertEqual(tuple(ledger.events),())

    # ADP-T12 / DAI-T02: inaccessible source cannot be sole support.
    def test_12_inaccessible_only_support_cannot_be_corroborated(self):
        p=fixture(); p["doc_sources"][0]["access_status"]="INACCESIBLE"
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # ADP-T13: strict mode rejects unknown envelope fields.
    def test_13_unknown_envelope_field_is_rejected(self):
        p=fixture(); p["unprocessed_extension"]={"x":1}
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # ADP-T14: canonical digest is stable and changes on content mutation.
    def test_14_hash_is_deterministic_and_content_sensitive(self):
        p=fixture(); h1=canonical_hash(p); h2=canonical_hash(deepcopy(p))
        q=deepcopy(p); q["doc_case"]["title"]="alterado"
        self.assertEqual(h1,h2); self.assertNotEqual(h1,canonical_hash(q))
        q["payload_hash"]="0"*64
        r=import_documentary_case(q)
        self.assertEqual(r.execution_status,"INVALID")
        captured=fixture(); add_publication(captured)
        captured["publications"][0]["content_hash"]="0"*64
        self.assertEqual(import_documentary_case(captured).execution_status,"INVALID")

    # ADP-T15 / DAI-T10: forbidden validation/authorization commands are rejected.
    def test_15_forbidden_claim_validation_or_authorization_is_rejected(self):
        p=fixture(); p["authorization_granted"]=True
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIsNone(r.event)

    # ADP-T16: institutional convergence cannot become endorsement.
    def test_16_convergence_does_not_become_starkcore_endorsement(self):
        p=fixture()
        p["doc_claims"][0]["text"]="Microsoft validó StarkCore."
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # DAI-T05: corrected claims require previous wording and DocChange.
    def test_17_corrected_claim_requires_append_only_change(self):
        p=fixture(); p["doc_claims"][0]["doc_status"]="CORREGIDA"
        p["doc_claims"][0]["previous_claim_id"]="C0"
        p["doc_claims"][0]["previous_text"]="Formulación anterior."
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # DAI-T07: limitation ceiling cannot be exceeded.
    def test_18_limitation_ceiling_blocks_status_promotion(self):
        p=fixture()
        p["doc_limitations"]=[{
            "limitation_id":"L1","claim_ids":["C1"],"description":"Origen no autenticado",
            "maximum_status":"INSCRITO","rationale":"Captura sin permalink.",
        }]
        p["doc_claims"][0]["limitation_ids"]=["L1"]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")

    # DAI-T11: incomplete payload emits no successful event.
    def test_19_missing_required_envelope_field_is_incomplete(self):
        p=fixture(); del p["doc_changes"]
        ledger=DocumentaryEventLedger(); r=import_documentary_case(p,ledger)
        self.assertEqual(r.execution_status,"INCOMPLETE")
        self.assertEqual(tuple(ledger.events),())


    # DAI-T03: interested source may establish its own statement, not its material truth.
    def test_21_interested_issuer_cannot_support_its_own_material_claim(self):
        p=fixture()
        p["doc_relations"][0]["relation_type"]="SUPPORTS"
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIn("INTERESTED_SOURCE_SUPPORTS_MATERIAL_CLAIM",r.errors[0])

    # DAI-T06: a proposed revision must preserve the exact prior history prefix.
    def test_22_change_history_is_append_only(self):
        from chip4_elements.documentary_outputs import validate_append_only_changes
        old=[{"change_id":"CH-1","target_id":"C1","previous_value":"v0","new_value":"v1"}]
        self.assertTrue(validate_append_only_changes(old,old+[{
            "change_id":"CH-2","target_id":"C1","previous_value":"v1","new_value":"v2"
        }]))
        with self.assertRaisesRegex(ValueError,"NOT_APPEND_ONLY"):
            validate_append_only_changes(old,[{
                "change_id":"CH-1","target_id":"C1","previous_value":"v0","new_value":"tampered"
            }])

    # DAI-T12: AuditRun VALID is execution status, never claim truth.
    def test_23_audit_run_valid_does_not_establish_claim_truth(self):
        from chip4_elements.documentary_outputs import interpret_audit_run
        result=interpret_audit_run({"audit_run_id":"AR-1","execution_status":"VALID"})
        self.assertEqual(result["execution_status"],"VALID")
        self.assertEqual(result["claims_truth"],"NOT_ASSESSED")
        self.assertEqual(result["authorization"],"NOT_GRANTED")
        with self.assertRaisesRegex(ValueError,"CANNOT_ASSERT_CLAIM_TRUTH"):
            interpret_audit_run({"execution_status":"VALID","claims_truth":"TRUE"})

    # DAI-T13: every assertion in a response draft must cite known claims.
    def test_24_response_draft_rejects_assertion_without_claim_refs(self):
        from chip4_elements.documentary_outputs import validate_response_draft
        draft={
            "response_id":"RD-1","case_id":"TEST-CASE-001","audit_run_id":"AR-1",
            "target_publication_id":"P-X","text":"Respuesta sustentada.",
            "claim_refs":["C1"],"caveats":["No autentica identidad."],
            "assertions":[{"assertion_id":"AS-1","text":"Microsoft publicó una propuesta."}],
        }
        with self.assertRaisesRegex(ValueError,"RESPONSE_ASSERTION_UNSUPPORTED"):
            validate_response_draft(draft,fixture()["doc_claims"])
        draft["assertions"][0]["claim_refs"]=["C1"]
        result=validate_response_draft(draft,fixture()["doc_claims"])
        self.assertFalse(result["published"])
        self.assertEqual(result["approval_status"],"DRAFT")

    # Durable ledger: import survives process/instance recreation and verifies chain.
    def test_25_sqlite_ledger_persists_and_verifies_import(self):
        from chip4_elements.persistent_ledger import SQLiteDocumentaryEventLedger
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"epis.sqlite3"
            first=SQLiteDocumentaryEventLedger(path)
            report=import_documentary_case(fixture(),first)
            self.assertEqual(report.execution_status,"VALID")
            self.assertEqual(len(first.events),1)
            reopened=SQLiteDocumentaryEventLedger(path)
            self.assertTrue(reopened.verify(reopened.events))
            self.assertEqual(reopened.events[0]["kind"],"DOCUMENTARY_CASE_IMPORTED")
            self.assertEqual(reopened.events[0]["event_hash"],first.events[0]["event_hash"])

    # Durable ledger: tampering with stored event bytes is detected on reopen.
    def test_26_sqlite_ledger_detects_persisted_tampering(self):
        import sqlite3
        from chip4_elements.persistent_ledger import SQLiteDocumentaryEventLedger
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"epis.sqlite3"
            ledger=SQLiteDocumentaryEventLedger(path)
            import_documentary_case(fixture(),ledger)
            with sqlite3.connect(path) as connection:
                row=connection.execute("SELECT event_json FROM events WHERE sequence=0").fetchone()
                altered=row[0].replace("DOCUMENTARY_CASE_IMPORTED","CLAIM_VALIDATED")
                connection.execute("UPDATE events SET event_json=? WHERE sequence=0",(altered,))
                connection.commit()
            with self.assertRaisesRegex(ValueError,"LEDGER_HASH_CHAIN_INVALID"):
                SQLiteDocumentaryEventLedger(path)


    # The documentary SQLite ledger cannot be used to append authority/validation events.
    def test_27_documentary_ledgers_reject_non_documentary_event_kinds(self):
        from chip4_elements.persistent_ledger import SQLiteDocumentaryEventLedger
        memory=DocumentaryEventLedger()
        with self.assertRaisesRegex(ValueError,"solo admite DOCUMENTARY_CASE_IMPORTED"):
            memory.append(actor_id="x",role="x",kind="CLAIM_VALIDATED",payload={})
        with tempfile.TemporaryDirectory() as directory:
            durable=SQLiteDocumentaryEventLedger(Path(directory)/"epis.sqlite3")
            with self.assertRaisesRegex(ValueError,"solo admite DOCUMENTARY_CASE_IMPORTED"):
                durable.append(actor_id="x",role="x",kind="CLAIM_VALIDATED",payload={})
            self.assertEqual(len(durable.events),0)

    # A valid correction preserves exact prior and replacement text in DocChange.
    def test_28_corrected_claim_requires_matching_append_only_change_record(self):
        p=fixture()
        claim=p["doc_claims"][0]
        claim["doc_status"]="CORREGIDA"
        claim["previous_claim_id"]="C0"
        claim["previous_text"]="Formulación anterior."
        p["doc_changes"]=[{
            "change_id":"CH-1","target_id":"C1","change_type":"TEXT_CORRECTION",
            "previous_value":"Formulación anterior.",
            "new_value":claim["text"],
            "reason":"Corrección trazable de la formulación.",
            "changed_at":"2026-12-08T00:00:00Z",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"VALID",r.errors)

    # DAI-T08/09: the real Microsoft package imports once and only as documentary data.
    def test_20_microsoft_fixture_imports_without_claim_or_authority_events(self):
        import json
        from pathlib import Path
        path = Path("examples/documentary_cases/MICROSOFT-AI-SAFETY-2026-12.json")
        p = json.loads(path.read_text(encoding="utf-8"))
        ledger=DocumentaryEventLedger()
        r=import_documentary_case(p,ledger)
        self.assertEqual(r.execution_status,"VALID",r.errors)
        self.assertEqual(r.objects["sources"],3)
        self.assertEqual(r.objects["claims"],4)
        self.assertEqual(len(ledger.events),1)
        self.assertEqual(ledger.events[0]["kind"],"DOCUMENTARY_CASE_IMPORTED")
        self.assertNotIn("CLAIM_VALIDATED",[e["kind"] for e in ledger.events])
        self.assertNotIn("AUTHORIZATION_GRANTED",[e["kind"] for e in ledger.events])
        self.assertEqual(r.event["payload"]["payload_hash"],r.input_hash)
        matrix = {(x["claim_id"],x["source_id"]):x["result"] for x in r.source_claim_matrix}
        self.assertEqual(matrix[("A2","F-BLOG-01")],"FOUND")
        self.assertEqual(matrix[("A2","F-PDF-01")],"NOT_FOUND")
        self.assertEqual(matrix[("A3","F-X-01")],"FOUND")


    # ADP-T29: a fully referenced discrepancy is accepted as a first-class object.
    def test_29_valid_discrepancy_is_preserved_as_structured_object(self):
        p=fixture()
        p["doc_sources"].append({
            "source_id":"S-BLOG","source_type":"PRIMARIA_OFICIAL",
            "locator":"https://example.test/blog","issuer":"Microsoft",
            "access_status":"LEIDO_COMPLETO",
        })
        p["doc_case"]["source_refs"].append("S-BLOG")
        p["doc_relations"].append({
            "relation_id":"R2","claim_id":"C1","source_id":"S-BLOG",
            "relation_type":"CONTRADICTS","strength":"PARTIAL",
            "rationale":"El artículo presenta una formulación distinta.",
        })
        p["doc_claims"][0]["relation_ids"].append("R2")
        p["doc_claims"][0]["doc_status"]="LIMITADO"
        p["doc_claims"][0]["status_note"]="Existe una relación de contradicción que limita el alcance de la afirmación."
        p["doc_discrepancies"]=[{
            "discrepancy_id":"D1","discrepancy_type":"INCONSISTENCY",
            "description":"La formulación del PDF y la del artículo no coinciden en el alcance.",
            "claim_ids":["C1"],"source_ids":["S-PDF","S-BLOG"],
            "relation_ids":["R1","R2"],"status":"OPEN",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"VALID",r.errors)
        self.assertEqual(r.objects["discrepancies"],1)

    # ADP-T30: discrepancy references must resolve to existing claims, sources and relations.
    def test_30_discrepancy_rejects_unknown_relation_reference(self):
        p=fixture()
        p["doc_discrepancies"]=[{
            "discrepancy_id":"D1","discrepancy_type":"OTHER",
            "description":"Divergencia documentada.","claim_ids":["C1"],
            "source_ids":["S-PDF"],"relation_ids":["R-MISSING"],"status":"OPEN",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIn("DISCREPANCY_RELATION_REF_INVALID",r.errors[0])

    # ADP-T31: relations cannot be attached to a discrepancy outside its declared scope.
    def test_31_discrepancy_rejects_relation_outside_claim_source_scope(self):
        p=fixture()
        p["doc_sources"].append({
            "source_id":"S-BLOG","source_type":"PRIMARIA_OFICIAL",
            "locator":"https://example.test/blog","issuer":"Microsoft",
            "access_status":"LEIDO_COMPLETO",
        })
        p["doc_case"]["source_refs"].append("S-BLOG")
        p["doc_relations"].append({
            "relation_id":"R2","claim_id":"C1","source_id":"S-BLOG",
            "relation_type":"CONTEXTUALIZES","strength":"PARTIAL","rationale":"Contexto.",
        })
        p["doc_claims"][0]["relation_ids"].append("R2")
        p["doc_discrepancies"]=[{
            "discrepancy_id":"D1","discrepancy_type":"OTHER",
            "description":"Divergencia documentada.","claim_ids":["C1"],
            "source_ids":["S-PDF"],"relation_ids":["R2"],"status":"OPEN",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIn("DISCREPANCY_RELATION_SCOPE_MISMATCH",r.errors[0])

    # ADP-T32: resolved discrepancies require a documented decision and timestamp.
    def test_32_resolved_discrepancy_requires_resolution_record(self):
        p=fixture()
        p["doc_discrepancies"]=[{
            "discrepancy_id":"D1","discrepancy_type":"OTHER",
            "description":"Divergencia documentada.","claim_ids":["C1"],
            "source_ids":["S-PDF"],"relation_ids":["R1"],"status":"RESOLVED",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIn("DISCREPANCY_RESOLUTION_NOTE_REQUIRED",r.errors[0])

    # ADP-T33: preserved tension requires an explicit rationale and valid date.
    def test_33_preserved_tension_requires_rationale_and_iso_timestamp(self):
        p=fixture()
        p["doc_discrepancies"]=[{
            "discrepancy_id":"D1","discrepancy_type":"OTHER",
            "description":"Dos fuentes mantienen formulaciones divergentes.",
            "claim_ids":["C1"],"source_ids":["S-PDF"],"relation_ids":["R1"],
            "status":"PRESERVED_TENSION","resolution_note":"La evidencia disponible no permite armonizarlas.",
            "resolved_at":"fecha desconocida",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIn("DISCREPANCY_RESOLVED_AT_INVALID",r.errors[0])

    # ADP-T34: OPEN discrepancies cannot carry resolution metadata.
    def test_34_open_discrepancy_rejects_resolution_metadata(self):
        p=fixture()
        p["doc_discrepancies"]=[{
            "discrepancy_id":"D1","discrepancy_type":"OTHER",
            "description":"Divergencia pendiente.","claim_ids":["C1"],
            "source_ids":["S-PDF"],"relation_ids":["R1"],"status":"OPEN",
            "resolution_note":"No debe existir aún.",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIn("OPEN_DISCREPANCY_HAS_RESOLUTION",r.errors[0])

    # ADP-T35: a relation cited by a discrepancy must also be indexed by its claim.
    def test_35_claim_relation_index_must_match_relation_objects(self):
        p=fixture()
        p["doc_sources"].append({
            "source_id":"S-BLOG","source_type":"PRIMARIA_OFICIAL",
            "locator":"https://example.test/blog","issuer":"Microsoft",
            "access_status":"LEIDO_COMPLETO",
        })
        p["doc_case"]["source_refs"].append("S-BLOG")
        p["doc_relations"].append({
            "relation_id":"R2","claim_id":"C1","source_id":"S-BLOG",
            "relation_type":"CONTRADICTS","strength":"PARTIAL","rationale":"Formulación divergente.",
        })
        p["doc_discrepancies"]=[{
            "discrepancy_id":"D1","discrepancy_type":"INCONSISTENCY",
            "description":"Dos fuentes presentan alcances distintos.",
            "claim_ids":["C1"],"source_ids":["S-PDF","S-BLOG"],
            "relation_ids":["R1","R2"],"status":"OPEN",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIn("CLAIM_RELATION_INDEX_MISMATCH",r.errors[0])

    # ADP-T36: discrepancy status is a closed enum.
    def test_36_discrepancy_rejects_unknown_status(self):
        p=fixture()
        p["doc_discrepancies"]=[{
            "discrepancy_id":"D1","discrepancy_type":"OTHER",
            "description":"Divergencia documentada.","claim_ids":["C1"],
            "source_ids":["S-PDF"],"relation_ids":["R1"],"status":"CLOSED",
        }]
        r=import_documentary_case(p)
        self.assertEqual(r.execution_status,"INVALID")
        self.assertIn("DISCREPANCY_STATUS_INVALID",r.errors[0])


    # ADP-T37: import the authentic METR-Anthropic v0.4 case without rewriting its conclusions.
    def test_37_metr_anthropic_case_imports_with_historical_discrepancies(self):
        import json
        path = Path("examples/documentary_cases/METR-ANTHROPIC-2026-12.json")
        package = json.loads(path.read_text(encoding="utf-8"))
        from chip4_elements.persistent_ledger import SQLiteDocumentaryEventLedger
        with tempfile.TemporaryDirectory() as directory:
            ledger_path = Path(directory) / "metr.sqlite3"
            ledger = SQLiteDocumentaryEventLedger(ledger_path)
            report = import_documentary_case(package, ledger)
            self.assertEqual(report.execution_status, "VALID", report.errors)
            self.assertEqual(report.objects["sources"], 8)
            self.assertEqual(report.objects["claims"], 17)
            self.assertEqual(report.objects["relations"], 21)
            self.assertEqual(report.objects["discrepancies"], 7)
            self.assertEqual(report.objects["changes"], 1)
            self.assertEqual(len(ledger.events), 1)
            self.assertEqual(ledger.events[0]["kind"], "DOCUMENTARY_CASE_IMPORTED")
            reopened = SQLiteDocumentaryEventLedger(ledger_path)
            self.assertTrue(reopened.verify(reopened.events))
            self.assertEqual(reopened.events[0]["event_hash"], ledger.events[0]["event_hash"])
            self.assertEqual(reopened.events[0]["payload"]["case_id"], "METR-ANTHROPIC-2026-12")
            self.assertNotIn("CLAIM_VALIDATED", [e["kind"] for e in reopened.events])
            self.assertNotIn("AUTHORIZATION_GRANTED", [e["kind"] for e in reopened.events])
        self.assertEqual(
            {d["discrepancy_id"]: d["status"] for d in package["doc_discrepancies"]},
            {"D1": "PRESERVED_TENSION", "D2": "RESOLVED", "D3": "RESOLVED", "D4": "RESOLVED", "D5": "RESOLVED", "D6": "RESOLVED", "D7": "RESOLVED"},
        )
        corrected = next(c for c in package["doc_claims"] if c["claim_id"] == "A41")
        self.assertEqual(corrected["doc_status"], "CORREGIDA")
        self.assertEqual(corrected["previous_text"],
                         "La evaluación F2 era la misma evaluación que el programa integrado anunciado en F1.")
        self.assertEqual(package["doc_changes"][0]["target_id"], "A41")

    # ADP-T38: a real-case discrepancy cannot cite a relation outside its declared source scope.
    def test_38_metr_anthropic_case_rejects_out_of_scope_discrepancy_relation(self):
        import json
        path = Path("examples/documentary_cases/METR-ANTHROPIC-2026-12.json")
        package = json.loads(path.read_text(encoding="utf-8"))
        package["doc_discrepancies"][1]["source_ids"] = ["F2"]
        ledger = DocumentaryEventLedger()
        report = import_documentary_case(package, ledger)
        self.assertEqual(report.execution_status, "INVALID")
        self.assertIn("DISCREPANCY_RELATION_SCOPE_MISMATCH", report.errors[0])
        self.assertEqual(tuple(ledger.events), ())


    # ADP-T39: all seven METR-Anthropic discrepancies retain their declared treatment and scoped evidence.
    def test_39_metr_anthropic_d2_d4_d7_are_imported_with_distinct_claims(self):
        import json
        package = json.loads(Path("examples/documentary_cases/METR-ANTHROPIC-2026-12.json").read_text(encoding="utf-8"))
        by_id = {d["discrepancy_id"]: d for d in package["doc_discrepancies"]}
        self.assertEqual(set(by_id), {"D1","D2","D3","D4","D5","D6","D7"})
        self.assertEqual(by_id["D2"]["discrepancy_type"], "SCOPE_MISMATCH")
        self.assertEqual(by_id["D4"]["discrepancy_type"], "TEMPORAL_MISMATCH")
        self.assertEqual(by_id["D2"]["claim_ids"], ["D2-C1","D2-C2"])
        self.assertIn("estimación subjetiva global", by_id["D2"]["resolution_note"])
        self.assertIn("fecha del evento", by_id["D3"]["resolution_note"])
        self.assertIn("aspiración futura", by_id["D4"]["resolution_note"])
        self.assertIn("honorarios", by_id["D7"]["resolution_note"])
        claims = {c["claim_id"]: c for c in package["doc_claims"]}
        self.assertEqual(claims["D2-C1"]["doc_status"], "CORROBORADO")
        self.assertEqual(claims["D2-C2"]["doc_status"], "CORROBORADO")
        self.assertEqual(claims["D3-C1"]["doc_status"], "LIMITADO")
        self.assertEqual(claims["D4-C2"]["doc_status"], "INSCRITO")
        self.assertEqual(claims["A28"]["doc_status"], "CORROBORADO")

    # ADP-T40: date discrepancy rejects a source relation outside its declared scope.
    def test_40_metr_anthropic_d3_rejects_out_of_scope_source(self):
        import json
        package = json.loads(Path("examples/documentary_cases/METR-ANTHROPIC-2026-12.json").read_text(encoding="utf-8"))
        d3 = next(d for d in package["doc_discrepancies"] if d["discrepancy_id"] == "D3")
        d3["source_ids"] = ["F2"]
        ledger = DocumentaryEventLedger()
        report = import_documentary_case(package, ledger)
        self.assertEqual(report.execution_status, "INVALID")
        self.assertIn("DISCREPANCY_RELATION_SCOPE_MISMATCH", report.errors[0])
        self.assertEqual(tuple(ledger.events), ())

if __name__ == "__main__":
    unittest.main()
