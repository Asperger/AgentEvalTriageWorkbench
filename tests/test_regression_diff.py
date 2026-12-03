from agenteval.models.eval_result import Score
from agenteval.triage.differ import diff_runs


def test_new_and_fixed_failures():
    baseline = {"one": Score(case_id="one", passed=True), "two": Score(case_id="two", passed=False)}
    candidate = {"one": Score(case_id="one", passed=False), "two": Score(case_id="two", passed=True)}
    report = diff_runs("base", "candidate", baseline, candidate)
    assert report.new_failures == ["one"]
    assert report.fixed_failures == ["two"]
