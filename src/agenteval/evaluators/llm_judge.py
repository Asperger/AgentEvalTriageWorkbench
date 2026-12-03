from ..models.dataset import TestCase
from ..models.eval_result import FailureMode, Score
from ..models.trace import RunTrace
from .deterministic import DeterministicEvaluator


class LLMJudgeEvaluator(DeterministicEvaluator):
    """Optional no-network rubric hook. Replace with a provider in production."""

    def evaluate(self, case: TestCase, trace: RunTrace) -> Score:
        score = super().evaluate(case, trace)
        for assertion in case.assertions:
            if assertion.type == "groundedness":
                ok = bool(trace.citations) and bool(trace.answer)
                score.assertions["groundedness"] = ok
                if not ok:
                    score.failure_modes.append(FailureMode.RETRIEVAL_MISS)
        score.passed = all(score.assertions.values())
        score.failure_modes = list(dict.fromkeys(score.failure_modes))
        return score
