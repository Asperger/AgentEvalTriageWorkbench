from agenteval.models.eval_result import FailureMode, Score
from agenteval.models.trace import RunTrace, Span
from agenteval.triage.classifier import classify


def test_retrieval_miss_classification():
    score = Score(case_id="x", passed=False)
    trace = RunTrace(run_id="r", case_id="x", target="rag", spans=[Span(stage="retrieval", name="retrieve", output=[])])
    assert FailureMode.RETRIEVAL_MISS in classify(score, trace)
