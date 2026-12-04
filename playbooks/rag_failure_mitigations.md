# RAG Failure Mitigations

## Rough fixed-length chunking

The baseline slices Markdown paragraphs every `chunk_chars`, so a sentence or fact can cross a chunk boundary. Triage labels this intentional baseline behavior `rough_chunking` using the retrieval trace's `chunking_defect` field.

The candidate retrieves up to `candidate_k` chunks, merges adjacent chunks from the same source, and reranks the merged text by cosine similarity. Keep `chunk_chars` and `top_k` constant when comparing the configs so the reranking change is isolated.

The example uses `top_k: 1` and `chunk_chars: 67`. This size splits the retry-count and key-rotation facts across candidate chunks, while retaining the same chunking and top-k settings in both configs. Cases `rag-002` through `rag-005` exercise the resulting misses; the baseline's insufficient-evidence answer classifies as the existing `retrieval_miss` mode.

Run both configurations and inspect the comparison:

```powershell
agenteval run --cases examples/tech_docs_rag/cases.jsonl --config configs/baseline.yaml --run-id baseline
agenteval run --cases examples/tech_docs_rag/cases.jsonl --config configs/candidate_rerank.yaml --run-id candidate
agenteval diff baseline candidate
agenteval triage baseline
```

`agenteval diff` includes `config_changes`, showing retrieval algorithm, chunking defect status, candidate pool size, and rerank strategy beside per-case pass/fail outcomes. With the checked-in corpus and configs, `rag-002`, `rag-003`, `rag-004`, and `rag-005` should report `status: "fixed"`; the baseline triage classifies these as `retrieval_miss`. For production, use structure-aware chunk boundaries and keep reranking as a retrieval quality step.
