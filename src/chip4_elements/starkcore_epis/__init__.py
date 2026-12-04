"""StarkCore EPIS-001 deterministic multi-agent integrity prototype."""

from .runner import run_scenario
from .external import import_external_envelope, verify_external_envelope

__all__ = ["run_scenario", "import_external_envelope", "verify_external_envelope"]
