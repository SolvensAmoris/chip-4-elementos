"""DOCUMENTARY-CASE-IMPORT-ADAPTER-001.

Pure validation/normalization layer. It writes one import event only after a
complete preflight. It does not validate the truth of documentary claims.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from dataclasses import asdict, dataclass, field
import hashlib
import json
from typing import Any

from .starkcore_epis.ledger import EventLedger

SCHEMA = "DOCUMENTARY-CASE-IMPORT-ADAPTER-001"
VERSION = "0.1.1"
CONTRACT = "DOCUMENTARY-CASE-IMPORT-001"
CONTRACT_VERSION = "0.1.2"
IMPORT_EVENT = "DOCUMENTARY_CASE_IMPORTED"
FORBIDDEN = {
    "event_emitted", "epis_status", "authorization_granted",
    "claim_validated", "preflight_passed", "event_hash",
    "previous_event_hash", "payload_hash",
}
DOC_STATUSES = {
    "INSCRITO", "CORROBORADO", "LIMITADO", "NO_ESTABLECIDO",
    "NO_VERIFICADO", "CORREGIDA",
}
MAXIMUM_STATUSES = {"INSCRITO", "LIMITADO", "NO_ESTABLECIDO", "NO_VERIFICADO"}
DISCREPANCY_TYPES = {
    "CONTRADICTION", "INCONSISTENCY", "SCOPE_MISMATCH",
    "TEMPORAL_MISMATCH", "ATTRIBUTION_CONFLICT", "OMISSION", "OTHER",
}
DISCREPANCY_STATUSES = {"OPEN", "RESOLVED", "PRESERVED_TENSION"}
CLAIM_KINDS = {
    "FACTUAL", "QUOTATION", "NUMERICAL", "CAUSAL", "PREDICTIVE",
    "OPINION", "NORMATIVE", "META",
}
RELATION_TYPES = {
    "SUPPORTS", "DIRECT_ATTRIBUTION", "INDEPENDENT_CORROBORATION",
    "CONTRADICTS", "CONTEXTUALIZES", "DOES_NOT_ESTABLISH",
}
CHECK_RESULTS = {"FOUND", "NOT_FOUND", "NOT_CHECKED", "INACCESSIBLE", "AMBIGUOUS"}
SOURCE_TYPES = {
    "PRIMARY_ORIGINATOR", "PRIMARY_OBSERVER", "PRIMARY_OFFICIAL",
    "SECONDARY", "SECONDARY_AGENCY", "DATASET", "OTHER",
}
ACCESS_STATES = {"READ_COMPLETE", "CONSULTED", "NOT_RETRIEVED", "INACCESSIBLE", "PARTIAL"}
CAPTURE_STATES = {"COMPLETE", "PARTIAL", "UNAVAILABLE"}
CASE_TYPES = {"PUBLICATION_AUDIT", "DOCUMENTARY_CASE"}
CASE_STATES = {"DRAFT", "AUDITED_DRAFT", "CLOSED"}
ALLOWED_TOP = {
    "adapter_schema", "adapter_version", "target_contract",
    "target_contract_version", "doc_case", "doc_sources", "publications",
    "doc_claims", "source_claim_checks", "doc_relations",
    "doc_discrepancies", "doc_limitations", "doc_changes",
}
SOURCE_TYPE_MAP = {
    "PRIMARIA_OFICIAL": "PRIMARY_OFFICIAL",
    "PRIMARIA_ORIGINADOR": "PRIMARY_ORIGINATOR",
    "PRIMARIA_OBSERVADOR": "PRIMARY_OBSERVER",
    "SECUNDARIA": "SECONDARY",
    "SECUNDARIA_AGENCIA": "SECONDARY_AGENCY",
    "DATASET": "DATASET",
    "OTRA": "OTHER",
}
ACCESS_MAP = {
    "LEIDO_COMPLETO": "READ_COMPLETE",
    "CONSULTADO": "CONSULTED",
    "NO_RECUPERADO": "NOT_RETRIEVED",
    "INACCESIBLE": "INACCESSIBLE",
    "PARCIAL": "PARTIAL",
}


class DuplicateKeyError(ValueError):
    pass


class AdapterInputError(ValueError):
    def __init__(self, code: str, message: str, status: str = "INVALID"):
        super().__init__(message)
        self.code = code
        self.status = status


def _pairs_no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise DuplicateKeyError(f"clave JSON duplicada: {key}")
        out[key] = value
    return out


def loads_strict(raw: str) -> dict:
    try:
        value = json.loads(raw, object_pairs_hook=_pairs_no_duplicates)
    except (json.JSONDecodeError, DuplicateKeyError) as exc:
        raise AdapterInputError("JSON_PARSE_ERROR", str(exc)) from exc
    if not isinstance(value, dict):
        raise AdapterInputError("ROOT_NOT_OBJECT", "la raíz JSON debe ser un objeto")
    return value


def canonical_bytes(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise AdapterInputError("CANONICALIZATION_ERROR", str(exc)) from exc


def canonical_hash(value: dict) -> str:
    excluded = {"payload_hash", "previous_event_hash", "event_hash"}
    body = {k: v for k, v in value.items() if k not in excluded}
    return hashlib.sha256(canonical_bytes(body)).hexdigest()


def _require(obj, keys, label):
    if not isinstance(obj, dict):
        raise AdapterInputError("OBJECT_REQUIRED", f"{label} debe ser objeto")
    missing = [k for k in keys if k not in obj]
    if missing:
        raise AdapterInputError("MISSING_FIELDS", f"{label}: faltan {', '.join(missing)}", "INCOMPLETE")


def _unique(items, key, label):
    seen = set()
    for item in items:
        value = item.get(key)
        if not isinstance(value, str) or not value.strip():
            raise AdapterInputError("ID_INVALID", f"{label}.{key} debe ser texto no vacío")
        if value in seen:
            raise AdapterInputError("DUPLICATE_ID", f"{label}: ID duplicado {value}")
        seen.add(value)
    return seen


def _strings(value, label):
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise AdapterInputError("ARRAY_INVALID", f"{label} debe ser array de textos no vacíos")


def _map_source(source):
    item = deepcopy(source)
    st = item.get("source_type")
    ac = item.get("access_status")
    if st in SOURCE_TYPE_MAP:
        item["source_type"] = SOURCE_TYPE_MAP[st]
    if ac in ACCESS_MAP:
        item["access_status"] = ACCESS_MAP[ac]
    if item.get("source_type") not in SOURCE_TYPES:
        raise AdapterInputError("SOURCE_TYPE_INVALID", f"tipo de fuente no reconocido: {st}")
    if item.get("access_status") not in ACCESS_STATES:
        raise AdapterInputError("ACCESS_STATUS_INVALID", f"estado de acceso no reconocido: {ac}")
    return item


def _normalize_case(case):
    item = deepcopy(case)
    if item.get("status") == "BORRADOR_AUDITADO":
        item["status"] = "AUDITED_DRAFT"
    if item.get("status") not in CASE_STATES:
        raise AdapterInputError("CASE_STATUS_INVALID", "estado documental de caso inválido")
    if item.get("case_type", "DOCUMENTARY_CASE") not in CASE_TYPES:
        raise AdapterInputError("CASE_TYPE_INVALID", "case_type inválido")
    item.setdefault("case_type", "DOCUMENTARY_CASE")
    return item


def _check_source_claim(check, claims, sources):
    _require(check, (
        "check_id", "claim_id", "source_id", "check_type", "result",
        "search_scope", "method", "checked_at",
    ), "source_claim_check")
    if check["claim_id"] not in claims:
        raise AdapterInputError("UNKNOWN_CLAIM", f"check referencia claim inexistente: {check['claim_id']}")
    if check["source_id"] not in sources:
        raise AdapterInputError("UNKNOWN_SOURCE", f"check referencia source inexistente: {check['source_id']}")
    if check["result"] not in CHECK_RESULTS:
        raise AdapterInputError("CHECK_RESULT_INVALID", f"resultado de check inválido: {check['result']}")
    if check["result"] == "FOUND" and not check.get("evidence_locator"):
        raise AdapterInputError("FOUND_WITHOUT_LOCATOR", "FOUND exige evidence_locator")
    if check["result"] == "NOT_FOUND" and (
        not check.get("search_scope") or not check.get("method")
    ):
        raise AdapterInputError("NOT_FOUND_WITHOUT_SCOPE", "NOT_FOUND exige método y alcance")
    return deepcopy(check)


def _validate_package(package: dict) -> tuple[dict, str]:
    if not isinstance(package, dict):
        raise AdapterInputError("ROOT_NOT_OBJECT", "paquete debe ser objeto")
    unknown = set(package) - ALLOWED_TOP
    forbidden = set(package) & FORBIDDEN
    if forbidden:
        raise AdapterInputError("FORBIDDEN_CONTROL_FIELD", f"campo de control prohibido: {sorted(forbidden)}")
    if unknown:
        raise AdapterInputError("UNKNOWN_TOP_LEVEL_FIELD", f"campos desconocidos: {sorted(unknown)}")
    _require(package, ALLOWED_TOP, "envelope")
    if package["adapter_schema"] != SCHEMA or package["adapter_version"] != VERSION:
        raise AdapterInputError("ADAPTER_VERSION_MISMATCH", "schema o versión de adaptador no compatible")
    if package["target_contract"] != CONTRACT or package["target_contract_version"] != CONTRACT_VERSION:
        raise AdapterInputError("CONTRACT_VERSION_MISMATCH", "contrato destino no compatible")

    case = _normalize_case(package["doc_case"])
    _require(case, (
        "case_id", "title", "version", "status", "scope_in", "scope_out",
        "source_refs", "created_at", "cutoff_at", "epis_version",
    ), "doc_case")
    _strings(case["scope_in"], "scope_in")
    _strings(case["scope_out"], "scope_out")
    _strings(case["source_refs"], "source_refs")

    for name in ("doc_sources", "publications", "doc_claims", "source_claim_checks",
                 "doc_relations", "doc_discrepancies", "doc_limitations", "doc_changes"):
        if not isinstance(package[name], list):
            raise AdapterInputError("ARRAY_REQUIRED", f"{name} debe ser array")

    sources = [_map_source(s) for s in package["doc_sources"]]
    source_ids = _unique(sources, "source_id", "doc_sources")
    publications = deepcopy(package["publications"])
    publication_ids = _unique(publications, "publication_id", "publications")
    claims = deepcopy(package["doc_claims"])
    claim_ids = _unique(claims, "claim_id", "doc_claims")
    relation_ids = _unique(package["doc_relations"], "relation_id", "doc_relations")
    discrepancy_ids = _unique(package["doc_discrepancies"], "discrepancy_id", "doc_discrepancies")
    limitation_ids = _unique(package["doc_limitations"], "limitation_id", "doc_limitations")
    change_ids = _unique(package["doc_changes"], "change_id", "doc_changes")
    del discrepancy_ids, change_ids

    if not set(case["source_refs"]).issubset(source_ids):
        raise AdapterInputError("CASE_SOURCE_REF_MISSING", "source_refs contiene fuente inexistente")
    if case.get("case_type") == "PUBLICATION_AUDIT":
        if case.get("publication_id") not in publication_ids:
            raise AdapterInputError("PUBLICATION_REQUIRED", "PUBLICATION_AUDIT exige publication existente")
    for p in publications:
        _require(p, ("publication_id", "platform", "captured_at", "content_text",
                     "content_hash", "capture_status"), "publication")
        if p.get("canonical_url") and any(
            "permalink pendiente" in str(s.get("notes", "")).casefold()
            for s in sources if s.get("source_id") in case["source_refs"]
        ):
            raise AdapterInputError("INVENTED_PERMALINK", "la procedencia declara permalink pendiente pero la publicación trae URL")
        if p["capture_status"] not in CAPTURE_STATES:
            raise AdapterInputError("CAPTURE_STATUS_INVALID", "capture_status inválido")
        if p["capture_status"] == "UNAVAILABLE" and p["content_text"]:
            raise AdapterInputError("UNAVAILABLE_HAS_TEXT", "captura UNAVAILABLE no puede contener texto")
        if p["content_hash"] != hashlib.sha256(p["content_text"].encode("utf-8")).hexdigest():
            raise AdapterInputError("PUBLICATION_CONTENT_HASH_MISMATCH", "content_hash no coincide con el texto UTF-8 preservado")
        note = str(p.get("capture_note", "")).lower()
        if p["capture_status"] == "COMPLETE" and any(
            token in note for token in ("partial", "parcial", "obstruid", "recortad", "ocult")
        ):
            raise AdapterInputError("PARTIAL_CAPTURE_MISLABELED", "la nota describe una captura parcial marcada COMPLETE")
        if p.get("identity_verified") is True and (
            not p.get("canonical_url") or p["capture_status"] != "COMPLETE"
        ):
            raise AdapterInputError("IDENTITY_OVERCLAIM", "insignia/captura no autentica identidad sin origen recuperado e íntegro")
    for s in sources:
        _require(s, ("source_id", "source_type", "locator", "issuer", "access_status"), "doc_source")
    for c in claims:
        _require(c, ("claim_id", "case_id", "text", "claim_kind", "attribution",
                     "doc_status", "relation_ids", "limitation_ids", "status_note"), "doc_claim")
        if c["case_id"] != case["case_id"]:
            raise AdapterInputError("CLAIM_CASE_MISMATCH", f"{c['claim_id']} pertenece a otro caso")
        if c["claim_kind"] not in CLAIM_KINDS or c["doc_status"] not in DOC_STATUSES:
            raise AdapterInputError("CLAIM_ENUM_INVALID", f"enum inválido en {c['claim_id']}")
        _strings(c["relation_ids"], f"{c['claim_id']}.relation_ids")
        _strings(c["limitation_ids"], f"{c['claim_id']}.limitation_ids")
        if c["doc_status"] == "CORREGIDA":
            if not c.get("previous_claim_id") or not c.get("previous_text"):
                raise AdapterInputError("CORRECTION_HISTORY_MISSING", "CORREGIDA exige previous_claim_id y previous_text")
            if c["previous_text"] == c["text"]:
                raise AdapterInputError("CORRECTION_TEXT_UNCHANGED", "la formulación corregida debe diferir del texto previo")

    relations = deepcopy(package["doc_relations"])
    for rel in relations:
        _require(rel, ("relation_id", "claim_id", "source_id", "relation_type", "strength", "rationale"), "relation")
        if rel["claim_id"] not in claim_ids or rel["source_id"] not in source_ids:
            raise AdapterInputError("RELATION_REF_MISSING", "relación referencia claim/source inexistente")
        if rel["relation_type"] not in RELATION_TYPES:
            raise AdapterInputError("RELATION_TYPE_INVALID", "relation_type inválido")
        if rel["relation_type"] == "INDEPENDENT_CORROBORATION":
            claim = next(x for x in claims if x["claim_id"] == rel["claim_id"])
            source = next(x for x in sources if x["source_id"] == rel["source_id"])
            if source.get("issuer", "").strip().casefold() == claim.get("attribution", "").strip().casefold():
                raise AdapterInputError("SELF_CORROBORATION", "la fuente interesada no es corroboración independiente")
        if rel["relation_type"] == "SUPPORTS":
            claim = next(x for x in claims if x["claim_id"] == rel["claim_id"])
            source = next(x for x in sources if x["source_id"] == rel["source_id"])
            if source.get("issuer", "").strip().casefold() == claim.get("attribution", "").strip().casefold():
                raise AdapterInputError(
                    "INTERESTED_SOURCE_SUPPORTS_MATERIAL_CLAIM",
                    "una fuente interesada puede acreditar su propia declaración, no corroborar independientemente el hecho material declarado",
                )
    for claim in claims:
        related = [r for r in relations if r["claim_id"] == claim["claim_id"]]
        independent = [
            next(s for s in sources if s["source_id"] == r["source_id"])
            for r in related if r["relation_type"] == "INDEPENDENT_CORROBORATION"
        ]
        if independent:
            issuers = [str(s.get("issuer", "")).strip().casefold() for s in independent]
            if len(independent) < 2 or len(set(issuers)) != len(issuers):
                raise AdapterInputError("DEPENDENT_SOURCES_AS_INDEPENDENT", "la corroboración independiente exige al menos dos emisores distintos")
        if claim["doc_status"] == "CORROBORADO":
            supporting = [r for r in related if r["relation_type"] in {"SUPPORTS", "DIRECT_ATTRIBUTION", "INDEPENDENT_CORROBORATION"}]
            accessible = [
                next(s for s in sources if s["source_id"] == r["source_id"])
                for r in supporting
            ]
            if not any(s["access_status"] in {"READ_COMPLETE", "CONSULTED"} for s in accessible):
                raise AdapterInputError("CORROBORATION_WITHOUT_ACCESS", f"{claim['claim_id']} no tiene fuente de apoyo accesible")
        text = claim["text"].casefold()
        if ("validó starkcore" in text or "adoptó starkcore" in text) and not any(
            "starkcore" in str(s.get("notes", "")).casefold()
            for s in sources
        ):
            raise AdapterInputError("UNSUPPORTED_INSTITUTIONAL_ENDORSEMENT", "no se puede inferir adopción/validación de StarkCore")
    for c in claims:
        if not set(c["relation_ids"]).issubset(relation_ids):
            raise AdapterInputError("CLAIM_RELATION_REF_MISSING", f"relaciones faltantes en {c['claim_id']}")
        actual_relation_ids = {r["relation_id"] for r in relations if r["claim_id"] == c["claim_id"]}
        if set(c["relation_ids"]) != actual_relation_ids:
            raise AdapterInputError(
                "CLAIM_RELATION_INDEX_MISMATCH",
                f"relation_ids de {c['claim_id']} no coincide con las relaciones que apuntan a esa afirmación",
            )
        if not set(c["limitation_ids"]).issubset(limitation_ids):
            raise AdapterInputError("CLAIM_LIMITATION_REF_MISSING", f"limitaciones faltantes en {c['claim_id']}")

    limitations = deepcopy(package["doc_limitations"])
    for lim in limitations:
        _require(lim, ("limitation_id", "claim_ids", "description", "maximum_status", "rationale"), "limitation")
        if lim["maximum_status"] not in MAXIMUM_STATUSES:
            raise AdapterInputError("LIMITATION_STATUS_INVALID", "maximum_status inválido")
        if not set(lim["claim_ids"]).issubset(claim_ids):
            raise AdapterInputError("LIMITATION_CLAIM_REF_MISSING", "limitación referencia claim inexistente")
    # Apply ceilings. CORROBORADO and CORREGIDA cannot exceed any limitation ceiling.
    rank = {"INSCRITO": 0, "NO_VERIFICADO": 1, "NO_ESTABLECIDO": 2, "LIMITADO": 3, "CORROBORADO": 4, "CORREGIDA": 5}
    for c in claims:
        ceilings = [lim["maximum_status"] for lim in limitations if c["claim_id"] in lim["claim_ids"]]
        if ceilings and rank[c["doc_status"]] > min(rank[x] for x in ceilings):
            raise AdapterInputError("LIMITATION_CEILING_EXCEEDED", f"claim {c['claim_id']} excede techo de limitación")

    changes = deepcopy(package["doc_changes"])
    for change in changes:
        _require(change, ("change_id", "target_id", "change_type", "previous_value",
                          "new_value", "reason", "changed_at"), "change")
    for c in claims:
        if c["doc_status"] == "CORREGIDA":
            matching = [ch for ch in changes if ch["target_id"] == c["claim_id"]]
            if not matching:
                raise AdapterInputError("CORRECTION_CHANGE_MISSING", f"DocChange ausente para {c['claim_id']}")
            if not any(
                ch["previous_value"] == c["previous_text"] and ch["new_value"] == c["text"]
                for ch in matching
            ):
                raise AdapterInputError("CORRECTION_HISTORY_MISMATCH", f"DocChange no conserva previous_text/new_text de {c['claim_id']}")

    checks = [_check_source_claim(ch, claim_ids, source_ids) for ch in package["source_claim_checks"]]
    # Source-scoped findings are never copied to another source or converted to contradictions.
    for check in checks:
        if check["result"] == "NOT_FOUND" and check.get("derived_relation") == "CONTRADICTS":
            raise AdapterInputError("NOT_FOUND_AS_CONTRADICTION", "NOT_FOUND no implica CONTRADICTS")
        if check["result"] == "FOUND" and not check.get("evidence_locator"):
            raise AdapterInputError("FOUND_WITHOUT_LOCATOR", "FOUND exige localizador")

    discrepancies = deepcopy(package["doc_discrepancies"])
    relation_by_id = {rel["relation_id"]: rel for rel in relations}
    for d in discrepancies:
        _require(d, (
            "discrepancy_id", "discrepancy_type", "description",
            "claim_ids", "source_ids", "relation_ids", "status",
        ), "discrepancy")
        if d["discrepancy_type"] not in DISCREPANCY_TYPES:
            raise AdapterInputError("DISCREPANCY_TYPE_INVALID", "discrepancy_type inválido")
        if not isinstance(d["description"], str) or not d["description"].strip():
            raise AdapterInputError("DISCREPANCY_DESCRIPTION_EMPTY", "description de discrepancia no puede estar vacía")
        for field_name in ("claim_ids", "source_ids", "relation_ids"):
            values = d[field_name]
            _strings(values, f"discrepancy.{field_name}")
            if len(values) != len(set(values)):
                raise AdapterInputError("DISCREPANCY_DUPLICATE_REF", f"{field_name} contiene IDs duplicados")
            if not values:
                raise AdapterInputError("DISCREPANCY_REFS_EMPTY", f"{field_name} no puede estar vacío")
        if not set(d["claim_ids"]).issubset(claim_ids):
            raise AdapterInputError("DISCREPANCY_CLAIM_REF_INVALID", "claim_ids de discrepancia inválidos")
        if not set(d["source_ids"]).issubset(source_ids):
            raise AdapterInputError("DISCREPANCY_SOURCE_REF_INVALID", "source_ids de discrepancia inválidos")
        if not set(d["relation_ids"]).issubset(relation_ids):
            raise AdapterInputError("DISCREPANCY_RELATION_REF_INVALID", "relation_ids de discrepancia inválidos")
        for relation_id in d["relation_ids"]:
            rel = relation_by_id[relation_id]
            if rel["claim_id"] not in d["claim_ids"] or rel["source_id"] not in d["source_ids"]:
                raise AdapterInputError(
                    "DISCREPANCY_RELATION_SCOPE_MISMATCH",
                    "cada relación debe pertenecer a los claims y sources declarados por la discrepancia",
                )
        if d["status"] not in DISCREPANCY_STATUSES:
            raise AdapterInputError("DISCREPANCY_STATUS_INVALID", "status de discrepancia inválido")
        note = d.get("resolution_note")
        resolved_at = d.get("resolved_at")
        if d["status"] == "OPEN":
            if note not in (None, "") or resolved_at not in (None, ""):
                raise AdapterInputError("OPEN_DISCREPANCY_HAS_RESOLUTION", "OPEN no admite metadatos de resolución")
        else:
            if not isinstance(note, str) or not note.strip():
                raise AdapterInputError("DISCREPANCY_RESOLUTION_NOTE_REQUIRED", "RESOLVED/PRESERVED_TENSION exige resolution_note")
            if not isinstance(resolved_at, str) or not resolved_at.strip():
                raise AdapterInputError("DISCREPANCY_RESOLVED_AT_REQUIRED", "RESOLVED/PRESERVED_TENSION exige resolved_at ISO-8601")
            try:
                from datetime import datetime
                datetime.fromisoformat(resolved_at.replace("Z", "+00:00"))
            except ValueError as exc:
                raise AdapterInputError("DISCREPANCY_RESOLVED_AT_INVALID", "resolved_at debe ser ISO-8601") from exc

    normalized = {
        **deepcopy(package),
        "doc_case": case,
        "doc_sources": sources,
        "publications": publications,
        "doc_claims": claims,
        "source_claim_checks": checks,
        "doc_relations": relations,
        "doc_discrepancies": discrepancies,
        "doc_limitations": limitations,
        "doc_changes": changes,
    }
    digest = canonical_hash(normalized)
    return normalized, digest


class DocumentaryEventLedger(EventLedger):
    """EPIS-001 ledger constrained to documentary import events."""

    def append(self, *, actor_id: str, role: str, kind: str, payload: dict) -> dict:
        if kind != IMPORT_EVENT:
            raise ValueError("el ledger documental solo admite DOCUMENTARY_CASE_IMPORTED")
        return super().append(actor_id=actor_id, role=role, kind=kind, payload=payload)

    def append_import(self, payload: dict) -> dict:
        if payload.get("event_kind") != IMPORT_EVENT:
            raise ValueError("solo se permite DOCUMENTARY_CASE_IMPORTED")
        if any(e.get("kind") in {"CLAIM_VALIDATED", "AUTHORIZATION_GRANTED"} for e in self.events):
            raise ValueError("ledger contiene evento prohibido")
        return self.append(
            actor_id="documentary-import-adapter-001",
            role="DOCUMENTARY_IMPORT_ADAPTER",
            kind=IMPORT_EVENT,
            payload=payload,
        )

@dataclass
class ImportReport:
    execution_status: str
    input_hash: str | None
    objects: dict
    source_claim_matrix: list
    findings: list[str]
    errors: list[str]
    event: dict | None = None
    limitations: list[str] = field(default_factory=lambda: [
        "La importación acredita preflight estructural, no la verdad de las afirmaciones.",
        "Los checks describen resultados acotados por fuente; no prueban ausencia o falsedad global.",
    ])

    def as_dict(self):
        return asdict(self)


def import_documentary_case(package: dict | str, ledger: DocumentaryEventLedger | None = None) -> ImportReport:
    """Validate, normalize and append one DOCUMENTARY_CASE_IMPORTED event on PASS."""
    ledger = ledger if ledger is not None else DocumentaryEventLedger()
    try:
        raw = loads_strict(package) if isinstance(package, str) else deepcopy(package)
        normalized, digest = _validate_package(raw)
    except AdapterInputError as exc:
        return ImportReport(
            execution_status=exc.status, input_hash=None, objects={},
            source_claim_matrix=[], findings=[], errors=[f"{exc.code}: {exc}"],
        )
    except (TypeError, ValueError) as exc:
        return ImportReport(
            execution_status="INVALID", input_hash=None, objects={},
            source_claim_matrix=[], findings=[], errors=[f"INPUT_ERROR: {exc}"],
        )

    claims = normalized["doc_claims"]
    sources = normalized["doc_sources"]
    summary = dict(Counter(c["doc_status"] for c in claims))
    matrix = [{
        "claim_id": c["claim_id"], "source_id": check["source_id"],
        "result": check["result"], "check_id": check["check_id"],
        "relation": (
            "SUPPORTS" if check["result"] == "FOUND"
            else "DOES_NOT_ESTABLISH" if check["result"] in {"NOT_FOUND", "NOT_CHECKED", "INACCESSIBLE", "AMBIGUOUS"}
            else None
        ),
    } for c in claims for check in normalized["source_claim_checks"] if check["claim_id"] == c["claim_id"]]
    event_payload = {
        "event_kind": IMPORT_EVENT,
        "case_id": normalized["doc_case"]["case_id"],
        "case_version": normalized["doc_case"]["version"],
        "publication_id": normalized["doc_case"].get("publication_id"),
        "claim_count": len(claims),
        "source_count": len(sources),
        "doc_status_summary": summary,
        "payload_hash": digest,
    }
    event = ledger.append_import(event_payload)
    return ImportReport(
        execution_status="VALID", input_hash=digest,
        objects={
            "case": 1, "publications": len(normalized["publications"]),
            "sources": len(sources), "claims": len(claims),
            "relations": len(normalized["doc_relations"]),
            "discrepancies": len(normalized["doc_discrepancies"]),
            "limitations": len(normalized["doc_limitations"]),
            "changes": len(normalized["doc_changes"]),
        },
        source_claim_matrix=matrix,
        findings=[
            "Preflight estructural superado.",
            "Los estados documentales se conservaron; no se emitió validación de claims.",
        ],
        errors=[], event=event,
    )

# CI trigger: adapter implementation review 2026-12-08.
