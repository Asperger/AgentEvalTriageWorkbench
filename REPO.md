agenteval-triage-workbench/
├── pyproject.toml                  # Package and dependency management (uv / poetry / pip)
├── .env.example                    # Template for API keys and model endpoints
├── README.md
│
├── configs/                        # Experiment configurations for A/B comparisons & regression gates
│   ├── baseline.yaml               # Baseline config (e.g., gpt-4o-mini, chunk_size=512, top_k=3)
│   └── candidate_rerank.yaml       # Candidate config (e.g., added reranker, updated system prompt)
│
├── examples/                       # Realistic customer edge-case suites (Golden & Adversarial Sets)
│   ├── tech_docs_rag/              # Scenario 1: Technical docs Q&A (tests retrieval misses, version conflicts, truncation)
│   │   ├── corpus/                 # Sample knowledge base documents (Markdown / PDF)
│   │   └── cases.jsonl             # 30 test cases with edge-case traps and expected assertions
│   └── support_workflow_agent/     # Scenario 2: Multi-step tool calling (tests schema errors, ambiguous specs)
│       └── cases.jsonl
│
├── src/agenteval/                  # Core evaluation and triage engine source code
│   ├── __init__.py
│   ├── cli.py                      # Typer CLI entrypoint (`agenteval run`, `diff`, `triage`, `report`)
│   │
│   ├── models/                     # Strongly-typed data contracts (Pydantic v2 Schemas)
│   │   ├── dataset.py              # TestCase and AssertionSpec definitions
│   │   ├── trace.py                # RunTrace and stage-level Span (Retrieval / LLM / Tool) schemas
│   │   └── eval_result.py          # Score, FailureMode enum, and DiffReport structures
│   │
│   ├── targets/                    # System-under-test abstractions (simulating customer architectures)
│   │   ├── base.py                 # BaseTarget interface (accepts inputs and emits structured RunTraces)
│   │   ├── rag_pipeline.py         # Reference target: chunk -> retrieve -> rerank -> generate (fully instrumented)
│   │   └── tool_agent.py           # Reference target: multi-step function-calling agent
│   │
│   ├── evaluators/                 # Grading modules (deterministic checks + model-based judges)
│   │   ├── base.py                 # BaseEvaluator interface
│   │   ├── deterministic.py        # Rule-based checks: schema validity, citations, tool calls, latency budgets
│   │   └── llm_judge.py            # LLM-as-a-Judge rubrics for groundedness and answer completeness
│   │
│   ├── triage/                     # Root-cause attribution and regression comparison engine
│   │   ├── classifier.py           # Assigns FailureMode tags based on stage spans and failed assertions
│   │   ├── differ.py               # Baseline-vs-candidate case-by-case diff and latency/cost trade-off analysis
│   │   └── playbook_gen.py         # Clusters recurring failure patterns into actionable Markdown playbooks
│   │
│   └── storage/                    # Persistence layer
│       └── sqlite_store.py         # SQLite + JSON storage for fast trace queries and cross-run diffing
│
├── tests/                          # Unit and deterministic integration tests (zero API token cost)
│   ├── test_deterministic_evals.py
│   ├── test_triage_classifier.py
│   └── test_regression_diff.py
│
└── playbooks/                      # Generated post-mortems and deployment best-practice guides
    └── rag_failure_mitigations.md