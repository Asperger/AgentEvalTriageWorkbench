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
agenteval diff --baseline baseline --candidate candidate
agenteval triage --run-id candidate
agenteval report --run-id candidate --output playbooks/rag_failure_mitigations.md
```

## Test

```powershell
pytest -q
ruff check src tests
```

## Dataset Format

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