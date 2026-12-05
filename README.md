# AgentEval & Triage Workbench

A deterministic evaluation, trace-inspection, and failure-mode triage workbench for LLM/agent workflows and retrieval pipelines. It turns ad-hoc prompt or retrieval changes into repeatable quality gates and structured regression reports.

## Features

- Structured Pydantic trace and score contracts
- Stage-level retrieval and generation spans
- Deterministic assertions for grounding, tool calls, citations, latency, and cost
- Failure-mode classification and regression comparison
- SQLite trace persistence
- Markdown deployment playbook generation
- Zero-token reference RAG and tool-agent fixtures

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Run an Evaluation

```powershell
agenteval run --cases examples/tech_docs_rag/cases.jsonl --config configs/baseline.yaml --run-id baseline
agenteval run --cases examples/tech_docs_rag/cases.jsonl --config configs/candidate_rerank.yaml --run-id candidate
```

The CLI persists traces and scores to `trace-store.sqlite` by default.

## Compare Releases

```powershell
agenteval diff baseline candidate
agenteval triage baseline
agenteval report candidate --output playbooks/rag_failure_mitigations.md
```

## Latency Metrics

Run latency is measured with a monotonic clock and saved per case in each trace and score. The mocked RAG generation stage sleeps for a random 5–30 ms; retrieval and tool stages record their measured elapsed time. Each `agenteval run` prints that run's nearest-rank P95 latency. Use `agenteval latency` to see P95 for every stored run and one overall P95 across all stored case traces. The mock delay can be adjusted in a run config with `llm_latency_min_ms` and `llm_latency_max_ms`.

## Test

```powershell
pytest -q
ruff check src tests
```

## Dataset Format/

Cases are JSONL records:

```json
{"id":"rag-001","question":"What is the export endpoint?","expected_answer":"POST /v1/exports","assertions":[{"type":"contains","expected":"POST /v1/exports"},{"type":"citations_required","expected":true}]}
```

Supported assertion types: `contains`, `answer_equals`, `answer_not_contains`, `citations_required`, `tool_call`, `latency_ms`, `cost_usd`, and `groundedness`.

## Architecture

```text
Golden / Edge-Case Datasets
            |
            v
Runner & Trace -> Evaluators & Failure Tagger -> Triage / Diff / Report
            |                    |                    |
            +--------------------+--------------------+
                                 v
                         SQLite Trace Store
```

## Baseline RAG Configuration

The baseline intentionally demonstrates rough fixed-length chunking: it slices each Markdown paragraph by character count, without respecting sentence boundaries. Its retrieval trace marks the chunking defect, and missing answers are classified as `retrieval_miss`. Retrieval uses:

- Fixed character slices within paragraphs
- Normalized term-frequency vectors
- Cosine similarity ranking
- Configurable `top_k`
- Deterministic generation for zero-token fixture evaluation

Configure it in `configs/baseline.yaml`:

```yaml
corpus_dir: examples/tech_docs_rag/corpus
rerank: false
top_k: 1
chunk_chars: 67
```

The checked-in configs use `top_k: 1` and `chunk_chars: 67` to make the character-boundary defect reproducible on the small example corpus. The retry count and key-rotation facts are split across chunks at this size.

The candidate config keeps the same chunk size and `top_k`, retrieves a wider candidate pool (`candidate_k`), joins adjacent chunks, and rescores the merged text. This recovers facts split across a chunk boundary while retaining deterministic behavior.

Each retrieval trace records chunking and reranking metadata. `agenteval diff` compares these settings as `config_changes` alongside case outcomes, so the baseline and candidate strategy difference remains visible even when both pass all cases.

## RAG Chunking Playbook

Reproduce and compare the two checked-in configurations:

```powershell
agenteval run --cases examples/tech_docs_rag/cases.jsonl --config configs/baseline.yaml --run-id baseline
agenteval run --cases examples/tech_docs_rag/cases.jsonl --config configs/candidate_rerank.yaml --run-id candidate
agenteval diff baseline candidate
agenteval triage baseline
```

The diff's `config_changes` should show `chunking_defect`, `candidate_k`, and `rerank_strategy`; case rows show any quality changes. The edge-case dataset includes boundary-split retry and key-rotation facts. Baseline triage classifies their missing answers as `retrieval_miss`; the candidate's adjacent-chunk merge recovers them. For production, prefer structure-aware chunk boundaries and retain reranking as a retrieval quality step.
