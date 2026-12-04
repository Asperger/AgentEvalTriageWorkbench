from ..models.eval_result import FailureMode, Score
from ..models.trace import RunTrace


def classify(score: Score, trace: RunTrace) -> list[FailureMode]:
    modes = set(score.failure_modes)
    retrieval_spans = [s for s in trace.spans if s.stage == "retrieval"]
    if retrieval_spans and (
        not retrieval_spans[0].output or trace.answer == "I cannot find sufficient evidence."
    ):
        modes.add(FailureMode.RETRIEVAL_MISS)
        modes.discard(FailureMode.UNKNOWN)
    if trace.tool_calls:
        for call in trace.tool_calls:
            if not call.get("arguments"):
                modes.add(FailureMode.TOOL_ARG_ERROR)
    if not modes:
        modes.add(FailureMode.NONE)
    return sorted(modes, key=lambda mode: mode.value)
