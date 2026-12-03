from agenteval.evaluators.deterministic import DeterministicEvaluator
from agenteval.models.dataset import AssertionSpec
from agenteval.models.dataset import TestCase as EvalCase
from agenteval.models.trace import RunTrace


def test_contains_and_citations():
    case = EvalCase(id="x", question="q", assertions=[
        AssertionSpec(type="contains", expected="answer"),
        AssertionSpec(type="citations_required"),
    ])
    trace = RunTrace(run_id="r", case_id="x", target="test", answer="the answer", citations=["chunk-1"])
    score = DeterministicEvaluator().evaluate(case, trace)
    assert score.passed


def test_latency_budget_failure():
    case = EvalCase(id="x", question="q", assertions=[AssertionSpec(type="latency_ms", max_ms=5)])
    trace = RunTrace(run_id="r", case_id="x", target="test", latency_ms=10)
    score = DeterministicEvaluator().evaluate(case, trace)
    assert not score.passed
