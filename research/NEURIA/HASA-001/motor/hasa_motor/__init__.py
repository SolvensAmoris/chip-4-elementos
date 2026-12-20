"""Motor HASA — capa 1 (agentes computacionales explícitos).

Estado: ESQUELETO TÉCNICO. Nada confirmatorio. Vocabulario normativo
controlado D1; transferencia como único criterio de adopción conductual;
UNKNOWN != PASS en toda clasificación.
"""

from .taxonomy import Verdict, Reason, Result, INVARIANTS
from .rng import CRN
from .ledger import Ledger, digest, canon
from .narrative import Narrative, SCHEMA_FIELDS
from .norm import Norm, Deontic, NormDecision, DEONTIC_VOCAB
from .memory import Memory, MEntradas, MTrayectoria
from .channels import Channel, LPkg, LBeh, render_text, parse_text
from .observability import ObservabilityMatrix, estimate_h2_generation
from .agent import Agent, PolicyParams
from .ablation import withdrawal_pair_decision, dependence_test, invariance_test
from .transfer import run_transfer, TransferReport
from .measurement import measure_retention
from .scenarios import Scenario, EXPOSURE_SCENARIOS, HELD_OUT_SCENARIOS
from .engine import EngineConfig, run, ENGINE_VERSION, R_SRC

__all__ = [n for n in dir() if not n.startswith("_")]