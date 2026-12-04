from agenteval.models.dataset import TestCase as EvalCase
from agenteval.targets.rag_pipeline import RagPipelineTarget


def test_cosine_prefers_matching_chunk():
    target = RagPipelineTarget("examples/tech_docs_rag/corpus", rerank=False, top_k=1)
    case = EvalCase(id="baseline", question="What is the export endpoint?", expected_answer="POST /v1/exports")

    trace = target.run(case, "baseline-run")

    assert trace.answer == "POST /v1/exports"
    assert trace.citations
    retrieval = trace.spans[0]
    assert retrieval.metadata["algorithm"] == "cosine_tfidf_baseline"
    assert retrieval.metadata["top_k"] == 1


def test_baseline_rejects_empty_corpus(tmp_path):
    target = RagPipelineTarget(tmp_path, rerank=False, top_k=3)
    case = EvalCase(id="empty", question="unknown", expected_answer="answer")

    trace = target.run(case, "empty-run")

    assert trace.answer == "I cannot find sufficient evidence."
    assert trace.citations == []
