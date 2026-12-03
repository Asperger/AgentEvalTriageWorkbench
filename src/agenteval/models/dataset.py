from pydantic import BaseModel, Field


class AssertionSpec(BaseModel):
    type: str
    expected: object = None
    field: str | None = None
    max_ms: int | None = None
    max_cost_usd: float | None = None


class TestCase(BaseModel):
    id: str
    question: str
    context: list[str] = Field(default_factory=list)
    expected_answer: str | None = None
    assertions: list[AssertionSpec] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
