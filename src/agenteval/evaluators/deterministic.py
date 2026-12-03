from ..models.dataset import TestCase
from ..models.eval_result import FailureMode, Score
from ..models.trace import RunTrace
from .base import BaseEvaluator


class DeterministicEvaluator(BaseEvaluator):
    def evaluate(self, case: TestCase, trace: RunTrace) -> Score:
        results: dict[str, bool] = {}
        modes: set[FailureMode] = set()

        for index, assertion in enumerate(case.assertions):
            key = f"{assertion.type}:{index}"
            if assertion.type == "contains":
                ok = assertion.expected is not None and str(assertion.expected).lower() in (trace.answer or "").lower()
            elif assertion.type == "latency_ms":
                ok = trace.latency_ms <= float(assertion.max_ms or 0)
                if not ok:
                    modes.add(FailureMode.LATENCY_BUDGET)
            elif assertion.type == "cost_usd":
                ok = trace.cost_usd <= float(assertion.max_cost_usd or 0)
                if not ok:
                    modes.add(FailureMode.COST_BUDGET)
            elif assertion.type == "citations_required":
                ok = bool(trace.citations)
                if not ok:
                    modes.add(FailureMode.RETRIEVAL_MISS)
            elif assertion.type == "tool_call":
                names = {call.get("tool") for call in trace.tool_calls}
                ok = assertion.expected in names
                if not ok:
                    modes.add(FailureMode.TOOL_ARG_ERROR)
            elif assertion.type == "answer_equals":
                ok = trace.answer == assertion.expected
            elif assertion.type == "answer_not_contains":
                ok = assertion.expected not in (trace.answer or "")
            else:
                ok = True
            results[key] = ok

        passed = all(results.values())
        if not passed and not modes:
            modes.add(FailureMode.UNKNOWN)
        return Score(case_id=case.id, passed=passed, assertions=results,
                     failure_modes=sorted(modes, key=lambda m: m.value),
                     answer=trace.answer, latency_ms=trace.latency_ms, cost_usd=trace.cost_usd)
