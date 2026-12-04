from enum import Enum

from pydantic import BaseModel, Field


class FailureMode(str, Enum):
    NONE = "none"
    RETRIEVAL_MISS = "retrieval_miss"
    CONTEXT_TRUNCATION = "context_truncation"
    TOOL_ARG_ERROR = "tool_arg_error"
    INSTRUCTION_DRIFT = "instruction_drift"
    AMBIGUOUS_SPEC = "ambiguous_spec"
    SCHEMA_ERROR = "schema_error"
    LATENCY_BUDGET = "latency_budget"
    COST_BUDGET = "cost_budget"
    UNKNOWN = "unknown"


class Score(BaseModel):
    case_id: str
    passed: bool
    assertions: dict[str, bool] = Field(default_factory=dict)
    failure_modes: list[FailureMode] = Field(default_factory=list)
    answer: str | None = None
    latency_ms: float = 0
    cost_usd: float = 0


class DiffRow(BaseModel):
    case_id: str
    baseline_passed: bool
    candidate_passed: bool
    status: str
    baseline_latency_ms: float
    candidate_latency_ms: float
    baseline_cost_usd: float
    candidate_cost_usd: float


class DiffReport(BaseModel):
    baseline_run: str
    candidate_run: str
    rows: list[DiffRow] = Field(default_factory=list)
    new_failures: list[str] = Field(default_factory=list)
    fixed_failures: list[str] = Field(default_factory=list)
    baseline_config: dict[str, object] = Field(default_factory=dict)
    candidate_config: dict[str, object] = Field(default_factory=dict)
    config_changes: dict[str, dict[str, object]] = Field(default_factory=dict)
