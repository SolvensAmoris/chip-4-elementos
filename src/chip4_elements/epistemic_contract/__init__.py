"""Contrato epistemológico para validar registros experimentales."""

from .schema import ContractRecord, parse_record
from .validator import ValidationReport, validate_record

__all__ = ["ContractRecord", "ValidationReport", "parse_record", "validate_record"]
