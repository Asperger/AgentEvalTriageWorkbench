from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field


class Span(BaseModel):
    stage: str
    name: str
    input: Any = None
    output: Any = None
    latency_ms: float = 0
    tokens: int = 0
    cost_usd: float = 0
    metadata: dict[str, Any] = Field(default_factory=dict)


class RunTrace(BaseModel):
    run_id: str
    case_id: str
    target: str
    answer: str | None = None
    spans: list[Span] = Field(default_factory=list)
    tool_calls: list[dict[str, Any]] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)
    latency_ms: float = 0
    tokens: int = 0
    cost_usd: float = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
