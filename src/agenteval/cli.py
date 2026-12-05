import uuid
from pathlib import Path

import typer
import yaml
from rich.console import Console
from rich.table import Table

from .evaluators.deterministic import DeterministicEvaluator
from .metrics import percentile
from .models.dataset import TestCase
from .storage.sqlite_store import SQLiteStore
from .targets.rag_pipeline import RagPipelineTarget
from .triage.classifier import classify
from .triage.differ import diff_runs

app = typer.Typer(help="AgentEval & Triage Workbench")
console = Console()


def load_cases(path: str) -> list[TestCase]:
    cases = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            cases.append(TestCase.model_validate_json(line))
    return cases


@app.command()
def run(cases: str = "examples/tech_docs_rag/cases.jsonl", config: str = "configs/baseline.yaml",
        run_id: str | None = None, db: str = "trace-store.sqlite") -> None:
    settings = yaml.safe_load(Path(config).read_text(encoding="utf-8")) if Path(config).exists() else {}
    corpus = settings.get("corpus_dir", "examples/tech_docs_rag/corpus")
    rerank = bool(settings.get("rerank", False))
    top_k = int(settings.get("top_k", 3))
    chunk_chars = int(settings.get("chunk_chars", 800))
    llm_latency_min_ms = float(settings.get("llm_latency_min_ms", 5.0))
    llm_latency_max_ms = float(settings.get("llm_latency_max_ms", 30.0))
    target = RagPipelineTarget(
        corpus,
        rerank=rerank,
        top_k=top_k,
        chunk_chars=chunk_chars,
        candidate_k=int(settings.get("candidate_k", 8)),
        llm_latency_min_ms=llm_latency_min_ms,
        llm_latency_max_ms=llm_latency_max_ms,
    )
    evaluator = DeterministicEvaluator()
    store = SQLiteStore(db)
    current_run = run_id or uuid.uuid4().hex[:12]
    passed = 0
    latencies: list[float] = []

    table = Table(title=f"Run {current_run}")
    table.add_column("Case")
    table.add_column("Result")
    table.add_column("Latency ms")
    for case in load_cases(cases):
        trace = target.run(case, current_run)
        score = evaluator.evaluate(case, trace)
        score.failure_modes = classify(score, trace)
        passed += score.passed
        latencies.append(trace.latency_ms)
        store.save_trace(current_run, target="rag_pipeline", trace=trace)
        store.save_score(current_run, score)
        table.add_row(case.id, "PASS" if score.passed else "FAIL", "%.2f" % trace.latency_ms)

    console.print(table)
    console.print(f"{passed}/{len(load_cases(cases))} passed")
    if latencies:
        console.print(f"P95 latency: {percentile(latencies):.2f} ms ({len(latencies)} cases)")


@app.command()
def latency(db: str = "trace-store.sqlite") -> None:
    """Show per-run and overall P95 latency for all stored traces."""
    store = SQLiteStore(db)
    traces_by_run = store.get_all_traces()
    table = Table(title="Latency by Run")
    table.add_column("Run")
    table.add_column("Cases", justify="right")
    table.add_column("P95 ms", justify="right")
    all_latencies: list[float] = []
    for run_id, traces in traces_by_run.items():
        latencies = [trace.latency_ms for trace in traces]
        all_latencies.extend(latencies)
        table.add_row(run_id, str(len(latencies)), f"{percentile(latencies):.2f}")
    console.print(table)
    if all_latencies:
        console.print(f"Overall P95 latency: {percentile(all_latencies):.2f} ms ({len(all_latencies)} traces)")
    else:
        console.print("No stored traces.")


@app.command()
def diff(baseline: str, candidate: str, db: str = "trace-store.sqlite") -> None:
    store = SQLiteStore(db)
    def retrieval_config(run_id: str) -> dict[str, object]:
        traces = store.get_traces(run_id)
        if not traces:
            return {}
        retrieval = next((span for span in next(iter(traces.values())).spans if span.stage == "retrieval"), None)
        if not retrieval:
            return {}
        config_keys = ("algorithm", "top_k", "chunk_chars", "chunking_strategy",
                       "chunking_defect", "candidate_k", "rerank_strategy")
        return {key: retrieval.metadata[key] for key in config_keys if key in retrieval.metadata}

    report = diff_runs(baseline, candidate, store.get_scores(baseline), store.get_scores(candidate),
                       retrieval_config(baseline), retrieval_config(candidate))
    console.print_json(data=report.model_dump(mode="json"))


@app.command()
def triage(run_id: str, db: str = "trace-store.sqlite") -> None:
    store = SQLiteStore(db)
    scores = store.get_scores(run_id)
    table = Table(title=f"Triage: {run_id}")
    table.add_column("Case")
    table.add_column("Failure modes")
    for case_id, score in scores.items():
        modes = ", ".join(mode.value for mode in score.failure_modes)
        table.add_row(case_id, modes or "none")
    console.print(table)


@app.command()
def report(run_id: str, output: str, db: str = "trace-store.sqlite") -> None:
    from .triage.playbook_gen import generate_playbook
    store = SQLiteStore(db)
    modes = []
    for score in store.get_scores(run_id).values():
        modes.extend(score.failure_modes)
    text = generate_playbook(modes)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(text, encoding="utf-8")
    console.print(f"Wrote {output}")


if __name__ == "__main__":
    app()
