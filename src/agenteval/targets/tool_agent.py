import time

from ..models.dataset import TestCase
from ..models.trace import RunTrace, Span


class ToolAgentTarget:
    def run(self, case: TestCase, run_id: str) -> RunTrace:
        run_started = time.perf_counter()
        tool_started = time.perf_counter()
        tool_calls = [{"tool": "lookup_account", "arguments": {"account_id": case.context[0]}}] if case.context else []
        tool_latency_ms = (time.perf_counter() - tool_started) * 1000
        spans = [Span(stage="tool", name="lookup_account", input=case.context,
                       output={"ok": bool(case.context)}, latency_ms=tool_latency_ms)]
        answer = case.expected_answer if case.expected_answer and case.context else "Missing required account context."
        trace = RunTrace(run_id=run_id, case_id=case.id, target="tool_agent", answer=answer,
                         spans=spans, tool_calls=tool_calls, latency_ms=0)
        trace.latency_ms = (time.perf_counter() - run_started) * 1000
        return trace
