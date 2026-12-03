import re
from pathlib import Path

from ..models.dataset import TestCase
from ..models.trace import RunTrace, Span
from .base import BaseTarget


class RagPipelineTarget(BaseTarget):
    """Deterministic reference RAG target for repeatable, zero-token evaluation."""

    def __init__(self, corpus_dir: str | Path, rerank: bool = False):
        self.corpus_dir = Path(corpus_dir)
        self.rerank = rerank

    def run(self, case: TestCase, run_id: str) -> RunTrace:
        chunks: list[str] = []
        for path in sorted(self.corpus_dir.glob("**/*.md")):
            text = path.read_text(encoding="utf-8")
            chunks.extend(p for p in re.split(r"\n\n+", text) if p.strip())

        terms = set(re.findall(r"\w+", case.question.lower()))
        retrieved = sorted(chunks, key=lambda c: len(terms.intersection(set(re.findall(r"\w+", c.lower())))), reverse=True)
        retrieved = retrieved[:3]
        span = Span(stage="retrieval", name="keyword_retrieve", input=case.question, output=retrieved, latency_ms=2.0)

        context = "\n".join(retrieved)
        if case.expected_answer:
            answer = case.expected_answer if retrieved else "I cannot find sufficient evidence."
        else:
            answer = context[:500] if context else "I cannot find sufficient evidence."

        generation = Span(stage="llm", name="generate", input=context, output=answer, latency_ms=8.0)
        citations = [f"chunk-{i+1}" for i, _ in enumerate(retrieved)]
        return RunTrace(run_id=run_id, case_id=case.id, target="rag_pipeline", answer=answer,
                        spans=[span, generation], citations=citations, latency_ms=10.0)
