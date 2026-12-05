import math
import random
import re
import time
from pathlib import Path

from ..models.dataset import TestCase
from ..models.trace import RunTrace, Span
from .base import BaseTarget


class RagPipelineTarget(BaseTarget):
    """Deterministic lexical RAG baseline for repeatable, zero-token evaluation."""

    def __init__(
        self,
        corpus_dir: str | Path,
        rerank: bool = False,
        top_k: int = 3,
        chunk_chars: int = 800,
        candidate_k: int = 8,
        llm_latency_min_ms: float = 5.0,
        llm_latency_max_ms: float = 30.0,
    ):
        self.corpus_dir = Path(corpus_dir)
        self.rerank = rerank
        self.top_k = max(1, top_k)
        self.chunk_chars = max(1, chunk_chars)
        self.candidate_k = max(self.top_k, candidate_k)
        self.llm_latency_min_ms = max(0.0, llm_latency_min_ms)
        self.llm_latency_max_ms = max(self.llm_latency_min_ms, llm_latency_max_ms)

    @staticmethod
    def _terms(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def _chunk_corpus(self) -> list[dict[str, str | int]]:
        chunks: list[dict[str, str | int]] = []
        for path in sorted(self.corpus_dir.glob("**/*.md")):
            source_chunk = 0
            paragraphs = re.split(r"\n\n+", path.read_text(encoding="utf-8"))
            for paragraph_index, paragraph in enumerate(paragraphs):
                paragraph = paragraph.strip()
                if not paragraph:
                    continue
                for start in range(0, len(paragraph), self.chunk_chars):
                    chunk = paragraph[start:start + self.chunk_chars].strip()
                    if chunk:
                        chunks.append({
                            "text": chunk,
                            "source": str(path.as_posix()),
                            "paragraph": paragraph_index,
                            "chunk": source_chunk,
                        })
                        source_chunk += 1
        return chunks

    @staticmethod
    def _tf(text: str) -> dict[str, float]:
        counts: dict[str, int] = {}
        for term in RagPipelineTarget._terms(text):
            counts[term] = counts.get(term, 0) + 1
        length = sum(counts.values())
        return {term: count / length for term, count in counts.items()} if length else {}

    @staticmethod
    def _cosine(left: dict[str, float], right: dict[str, float]) -> float:
        dot = sum(value * right.get(term, 0.0) for term, value in left.items())
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        return dot / (left_norm * right_norm) if left_norm and right_norm else 0.0

    def run(self, case: TestCase, run_id: str) -> RunTrace:
        run_started = time.perf_counter()
        retrieval_started = time.perf_counter()
        chunks = self._chunk_corpus()
        question_vector = self._tf(case.question)
        ranked = []

        for index, chunk in enumerate(chunks):
            score = self._cosine(question_vector, self._tf(str(chunk["text"])))
            ranked.append((score, index, chunk))

        ranked.sort(key=lambda item: (-item[0], item[1]))
        if self.rerank:
            candidates = ranked[:self.candidate_k]
            merged: dict[tuple[str, int], dict[str, str | int]] = {}
            for _, _, chunk in candidates:
                source, chunk_id = str(chunk["source"]), int(chunk["chunk"])
                paragraph_id = int(chunk["paragraph"])
                neighbors = [item for item in chunks
                             if item["source"] == source and int(item["paragraph"]) == paragraph_id
                             and abs(int(item["chunk"]) - chunk_id) <= 1]
                if neighbors:
                    start = min(int(item["chunk"]) for item in neighbors)
                    merged[(source, start)] = {
                        "text": " ".join(str(item["text"]) for item in neighbors),
                        "source": source, "chunk": start,
                    }
            reranked = [(self._cosine(question_vector, self._tf(str(chunk["text"]))), index, chunk)
                        for index, chunk in enumerate(merged.values())]
            reranked.sort(key=lambda item: (-item[0], item[1]))
            retrieved = reranked[:self.top_k]
        else:
            retrieved = ranked[:self.top_k]
        retrieved_text = [str(item[2]["text"]) for item in retrieved]
        retrieval_latency_ms = (time.perf_counter() - retrieval_started) * 1000

        retrieval_metadata = {
            "algorithm": "cosine_tfidf_baseline" if not self.rerank else "candidate_rerank",
            "top_k": self.top_k,
            "chunk_chars": self.chunk_chars,
            "chunking_strategy": "rough_fixed_length",
            "chunking_defect": not self.rerank,
            "candidate_k": self.candidate_k if self.rerank else None,
            "rerank_strategy": "adjacent_candidate_merge_then_cosine" if self.rerank else None,
            "scores": [
                {"score": round(item[0], 6), "source": item[2]["source"], "chunk": item[2]["chunk"]}
                for item in retrieved
            ],
        }
        retrieval = Span(
            stage="retrieval",
            name="lexical_cosine_retrieve",
            input=case.question,
            output=retrieved_text,
            latency_ms=retrieval_latency_ms,
            metadata=retrieval_metadata,
        )

        context = "\n".join(retrieved_text)
        if case.expected_answer:
            answer = (case.expected_answer if any(case.expected_answer.lower() in text.lower() for text in retrieved_text)
                      else "I cannot find sufficient evidence.")
        else:
            answer = context[:500] if context else "I cannot find sufficient evidence."

        simulated_delay_ms = random.uniform(self.llm_latency_min_ms, self.llm_latency_max_ms)
        generation_started = time.perf_counter()
        time.sleep(simulated_delay_ms / 1000)
        generation_latency_ms = (time.perf_counter() - generation_started) * 1000
        generation = Span(
            stage="llm",
            name="deterministic_generate",
            input=context,
            output=answer,
            latency_ms=generation_latency_ms,
            metadata={
                "provider": "deterministic",
                "rerank": self.rerank,
                "simulated_delay_ms": round(simulated_delay_ms, 3),
            },
        )
        citations = [
            f"{item[2]['source']}#chunk-{item[2]['chunk']}"
            for item in retrieved
        ]
        trace = RunTrace(
            run_id=run_id,
            case_id=case.id,
            target="rag_pipeline",
            answer=answer,
            spans=[retrieval, generation],
            citations=citations,
            latency_ms=0,
        )
        trace.latency_ms = (time.perf_counter() - run_started) * 1000
        return trace
