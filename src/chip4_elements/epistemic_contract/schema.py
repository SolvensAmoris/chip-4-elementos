"""Esquema estricto y huella de prerregistro del contrato epistemológico."""
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import math

class SchemaError(ValueError):
    pass

class IncompleteRecordError(SchemaError):
    """El registro carece de secciones o campos obligatorios."""

def _object(value, name):
    if not isinstance(value, dict):
        raise SchemaError(f"{name} debe ser un objeto")
    return value

def _required(obj, keys, name):
    missing = [key for key in keys if key not in obj]
    if missing:
        raise IncompleteRecordError(f"{name}: faltan campos {', '.join(missing)}")

def _string(value, name):
    if not isinstance(value, str) or not value.strip():
        raise SchemaError(f"{name} debe ser texto no vacío")
    return value

def _timestamp(value, name):
    _string(value, name)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise SchemaError(f"{name} debe ser una fecha ISO-8601") from exc
    if parsed.tzinfo is None:
        raise SchemaError(f"{name} debe incluir zona horaria")
    return parsed

def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and (
        not isinstance(value, float) or math.isfinite(value)
    )

def _is_scalar(value):
    return isinstance(value, (str, bool, int, float)) and (
        not isinstance(value, float) or math.isfinite(value)
    )

def _validate_condition_domain(value, name):
    if isinstance(value, dict):
        kind = value.get("kind")
        if kind == "range":
            expected = {"kind", "min", "max", "min_inclusive", "max_inclusive"}
            if set(value) != expected:
                raise SchemaError(f"{name}: rango requiere exactamente {sorted(expected)}")
            if not _is_number(value["min"]) or not _is_number(value["max"]):
                raise SchemaError(f"{name}: límites deben ser números finitos")
            if not isinstance(value["min_inclusive"], bool) or not isinstance(value["max_inclusive"], bool):
                raise SchemaError(f"{name}: inclusividad debe ser booleana")
            if value["min"] > value["max"]:
                raise SchemaError(f"{name}: el mínimo supera al máximo")
            if value["min"] == value["max"] and not (
                value["min_inclusive"] and value["max_inclusive"]
            ):
                raise SchemaError(f"{name}: rango vacío")
            return
        if kind == "set":
            if set(value) != {"kind", "values"} or not isinstance(value["values"], list) or not value["values"]:
                raise SchemaError(f"{name}: conjunto requiere lista no vacía y sin campos adicionales")
            values = value["values"]
            if any(not _is_scalar(item) for item in values):
                raise SchemaError(f"{name}: conjunto solo admite escalares finitos")
            for index, item in enumerate(values):
                if any(type(item) is type(prev) and item == prev for prev in values[:index]):
                    raise SchemaError(f"{name}: conjunto contiene duplicados")
            return
        raise SchemaError(f"{name}: descriptor de dominio desconocido")
    if not _is_scalar(value):
        raise SchemaError(f"{name}: use escalar, rango o conjunto explícito")

def protocol_payload(raw):
    """Campos congelados antes de ejecutar; excluye resultados y evidencia."""
    return {
        "claim": raw["claim"], "hypothesis": raw["hypothesis"],
        "invariant": raw["invariant"], "metric": raw["metric"],
        "tolerance": raw["tolerance"],
        "protocol": {
            "version": raw["protocol"]["version"],
            "preregistered_at": raw["protocol"]["preregistered_at"],
            "analysis_type": raw["protocol"]["analysis_type"],
        },
    }

def compute_protocol_hash(raw):
    canonical = json.dumps(
        protocol_payload(raw), sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()

@dataclass(frozen=True)
class ContractRecord:
    claim: dict
    hypothesis: dict
    invariant: dict
    metric: dict
    tolerance: dict
    protocol: dict
    outcome: dict
    evidence: dict
    authorization: dict

    @classmethod
    def from_dict(cls, raw: dict):
        raw = _object(raw, "registro")
        sections = {
            "claim": ("id", "statement", "scope"),
            "hypothesis": ("expected_result", "conditions"),
            "invariant": ("property", "applicable", "measurement_method"),
            "metric": ("name", "definition", "units"),
            "tolerance": ("value", "justification", "established_before_execution"),
            "protocol": ("version", "preregistered_at", "protocol_hash", "analysis_type"),
            "outcome": ("value", "rationale"),
            "evidence": ("data", "code_revision", "parameters", "hashes", "execution_record",
                         "execution_conditions", "protocol_hash", "executed_at", "deviations", "analysis_type"),
            "authorization": ("criterion", "authorized_by", "accepted_scope"),
        }
        parsed = {}
        for section, required in sections.items():
            if section not in raw:
                raise IncompleteRecordError(f"falta la sección {section}")
            value = _object(raw[section], section)
            _required(value, required, section)
            parsed[section] = value

        scopes = (
            ("claim.scope", parsed["claim"]["scope"]),
            ("evidence.execution_conditions", parsed["evidence"]["execution_conditions"]),
            ("authorization.accepted_scope", parsed["authorization"]["accepted_scope"]),
        )
        for scope_name, scope in scopes:
            _object(scope, scope_name)
            if set(scope) != {"system", "experiment", "conditions"}:
                raise SchemaError(f"{scope_name} contiene campos desconocidos")
            _required(scope, ("system", "experiment", "conditions"), scope_name)
            conditions = scope["conditions"]
            _string(scope["system"], f"{scope_name}.system")
            _string(scope["experiment"], f"{scope_name}.experiment")
            if scope_name == "claim.scope":
                _object(conditions, f"{scope_name}.conditions")
                if not conditions:
                    raise IncompleteRecordError(f"{scope_name}.conditions debe declarar al menos una dimensión")
                for key, domain in conditions.items():
                    _string(key, f"{scope_name}.conditions key")
                    _validate_condition_domain(domain, f"{scope_name}.conditions.{key}")
            else:
                # La ejecución y la autorización describen puntos realmente probados,
                # no rangos declarados ni productos cartesianos inferidos.
                if isinstance(conditions, dict):
                    points = [conditions]
                elif isinstance(conditions, list) and conditions:
                    points = conditions
                else:
                    raise IncompleteRecordError(f"{scope_name}.conditions debe contener uno o más puntos ejecutados")
                dimensions = None
                for index, point in enumerate(points):
                    _object(point, f"{scope_name}.conditions[{index}]")
                    if not point:
                        raise IncompleteRecordError(f"{scope_name}.conditions[{index}] no puede estar vacío")
                    if dimensions is None:
                        dimensions = set(point)
                    elif set(point) != dimensions:
                        raise SchemaError(f"{scope_name}.conditions debe usar las mismas dimensiones en todos los puntos")
                    for key, value in point.items():
                        _string(key, f"{scope_name}.conditions key")
                        if not _is_scalar(value):
                            raise SchemaError(f"{scope_name}.conditions.{key} debe ser un valor escalar exacto")

        _object(parsed["hypothesis"]["conditions"], "hypothesis.conditions")
        inv = parsed["invariant"]
        if not isinstance(inv["applicable"], bool):
            raise SchemaError("invariant.applicable debe ser booleano")
        _string(inv["property"], "invariant.property")
        _string(inv["measurement_method"], "invariant.measurement_method")

        tol = parsed["tolerance"]
        if not isinstance(tol["value"], str) or not tol["value"].strip():
            raise SchemaError("tolerance.value debe ser texto no vacío")
        if not isinstance(tol["established_before_execution"], bool):
            raise SchemaError("tolerance.established_before_execution debe ser booleano")
        _string(tol["justification"], "tolerance.justification")

        protocol = parsed["protocol"]
        _string(protocol["version"], "protocol.version")
        _timestamp(protocol["preregistered_at"], "protocol.preregistered_at")
        if not isinstance(protocol["analysis_type"], str) or protocol["analysis_type"] not in {"CONFIRMATORY", "EXPLORATORY"}:
            raise SchemaError("protocol.analysis_type debe ser CONFIRMATORY o EXPLORATORY")
        if not isinstance(protocol["protocol_hash"], str) or len(protocol["protocol_hash"]) != 64:
            raise SchemaError("protocol.protocol_hash debe ser SHA-256 hexadecimal")
        try:
            int(protocol["protocol_hash"], 16)
        except ValueError as exc:
            raise SchemaError("protocol.protocol_hash no es hexadecimal") from exc

        outcome = parsed["outcome"]
        allowed = {"SUPPORTED", "FAILED", "INDETERMINATE", "NOT_EVALUATED"}
        if not isinstance(outcome["value"], str) or outcome["value"] not in allowed:
            raise SchemaError(f"outcome.value debe pertenecer a {sorted(allowed)}")
        _string(outcome["rationale"], "outcome.rationale")

        evidence = parsed["evidence"]
        if not isinstance(evidence["data"], list) or not isinstance(evidence["deviations"], list):
            raise SchemaError("evidence.data y evidence.deviations deben ser listas")
        if not isinstance(evidence["analysis_type"], str) or evidence["analysis_type"] not in {"CONFIRMATORY", "EXPLORATORY"}:
            raise SchemaError("evidence.analysis_type debe ser CONFIRMATORY o EXPLORATORY")
        if protocol["analysis_type"] == "EXPLORATORY" and evidence["analysis_type"] == "CONFIRMATORY":
            raise SchemaError("un protocolo exploratorio no puede producir un análisis confirmatorio")
        for key in ("parameters", "hashes"):
            _object(evidence[key], f"evidence.{key}")
        for key in ("code_revision", "execution_record", "protocol_hash"):
            _string(evidence[key], f"evidence.{key}")
        executed = _timestamp(evidence["executed_at"], "evidence.executed_at")
        preregistered = _timestamp(protocol["preregistered_at"], "protocol.preregistered_at")
        if executed <= preregistered:
            raise SchemaError("la ejecución debe ocurrir después del prerregistro")

        auth = parsed["authorization"]
        for key in ("criterion", "authorized_by"):
            _string(auth[key], f"authorization.{key}")
        for key in ("id", "statement"):
            _string(parsed["claim"][key], f"claim.{key}")
        _string(parsed["hypothesis"]["expected_result"], "hypothesis.expected_result")
        for key in ("name", "definition", "units"):
            _string(parsed["metric"][key], f"metric.{key}")
        return cls(**parsed)

def parse_record(raw: dict) -> ContractRecord:
    return ContractRecord.from_dict(raw)
