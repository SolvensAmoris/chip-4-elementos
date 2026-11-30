"""Estructuras estrictas del contrato; usa solo la biblioteca estándar."""

from dataclasses import dataclass
from typing import Any


class SchemaError(ValueError):
    pass


def _object(value, name):
    if not isinstance(value, dict):
        raise SchemaError(f"{name} debe ser un objeto")
    return value


def _required(obj, keys, name):
    missing = [key for key in keys if key not in obj]
    if missing:
        raise SchemaError(f"{name}: faltan campos {', '.join(missing)}")


def _string(value, name):
    if not isinstance(value, str) or not value.strip():
        raise SchemaError(f"{name} debe ser texto no vacío")
    return value


@dataclass(frozen=True)
class ContractRecord:
    claim: dict
    hypothesis: dict
    invariant: dict
    metric: dict
    tolerance: dict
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
            "outcome": ("value", "rationale"),
            "evidence": ("data", "code_revision", "parameters", "hashes", "execution_record"),
            "authorization": ("criterion", "authorized_by", "accepted_scope"),
        }
        parsed = {}
        for section, required in sections.items():
            value = _object(raw.get(section), section)
            _required(value, required, section)
            parsed[section] = value

        claim_scope = _object(parsed["claim"]["scope"], "claim.scope")
        _required(claim_scope, ("system", "experiment", "conditions"), "claim.scope")
        _object(claim_scope["conditions"], "claim.scope.conditions")
        _object(parsed["hypothesis"]["conditions"], "hypothesis.conditions")

        inv = parsed["invariant"]
        if not isinstance(inv["applicable"], bool):
            raise SchemaError("invariant.applicable debe ser booleano")
        _string(inv["property"], "invariant.property")
        _string(inv["measurement_method"], "invariant.measurement_method")

        tol = parsed["tolerance"]
        if not isinstance(tol["established_before_execution"], bool):
            raise SchemaError("tolerance.established_before_execution debe ser booleano")
        _string(str(tol["value"]), "tolerance.value")
        _string(tol["justification"], "tolerance.justification")

        outcome = parsed["outcome"]
        allowed = {"SUPPORTED", "FAILED", "INDETERMINATE", "NOT_EVALUATED"}
        if outcome["value"] not in allowed:
            raise SchemaError(f"outcome.value debe pertenecer a {sorted(allowed)}")
        _string(outcome["rationale"], "outcome.rationale")

        evidence = parsed["evidence"]
        if not isinstance(evidence["data"], list):
            raise SchemaError("evidence.data debe ser una lista")
        for key in ("parameters", "hashes"):
            _object(evidence[key], f"evidence.{key}")
        for key in ("code_revision", "execution_record"):
            _string(evidence[key], f"evidence.{key}")

        auth = parsed["authorization"]
        _string(auth["criterion"], "authorization.criterion")
        _string(auth["authorized_by"], "authorization.authorized_by")
        accepted = _object(auth["accepted_scope"], "authorization.accepted_scope")
        _required(accepted, ("system", "experiment", "conditions"), "authorization.accepted_scope")
        _object(accepted["conditions"], "authorization.accepted_scope.conditions")

        for key in ("id", "statement"):
            _string(parsed["claim"][key], f"claim.{key}")
        _string(claim_scope["system"], "claim.scope.system")
        _string(claim_scope["experiment"], "claim.scope.experiment")
        _string(parsed["hypothesis"]["expected_result"], "hypothesis.expected_result")
        for key in ("name", "definition", "units"):
            _string(parsed["metric"][key], f"metric.{key}")
        return cls(**parsed)


def parse_record(raw: dict) -> ContractRecord:
    return ContractRecord.from_dict(raw)
