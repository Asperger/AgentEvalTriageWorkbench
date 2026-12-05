import json
import sqlite3
from pathlib import Path


class SQLiteStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.execute("CREATE TABLE IF NOT EXISTS runs (run_id TEXT PRIMARY KEY, target TEXT, created_at TEXT)")
        self.conn.execute("CREATE TABLE IF NOT EXISTS traces (run_id TEXT, case_id TEXT, trace_json TEXT, PRIMARY KEY(run_id, case_id))")
        self.conn.execute("CREATE TABLE IF NOT EXISTS scores (run_id TEXT, case_id TEXT, score_json TEXT, PRIMARY KEY(run_id, case_id))")
        self.conn.commit()

    def save_trace(self, run_id: str, target: str, trace) -> None:
        self.conn.execute("INSERT OR REPLACE INTO runs(run_id, target, created_at) VALUES (?, ?, ?)",
                          (run_id, target, trace.created_at.isoformat()))
        self.conn.execute("INSERT OR REPLACE INTO traces VALUES (?, ?, ?)",
                          (run_id, trace.case_id, json.dumps(trace.model_dump(mode="json"))))
        self.conn.commit()

    def save_score(self, run_id: str, score) -> None:
        self.conn.execute("INSERT OR REPLACE INTO scores VALUES (?, ?, ?)",
                          (run_id, score.case_id, json.dumps(score.model_dump(mode="json"))))
        self.conn.commit()

    def get_scores(self, run_id: str) -> dict[str, object]:
        from ..models.eval_result import Score
        rows = self.conn.execute("SELECT case_id, score_json FROM scores WHERE run_id=?", (run_id,)).fetchall()
        return {case_id: Score.model_validate_json(payload) for case_id, payload in rows}

    def get_traces(self, run_id: str) -> dict[str, object]:
        from ..models.trace import RunTrace
        rows = self.conn.execute("SELECT case_id, trace_json FROM traces WHERE run_id=?", (run_id,)).fetchall()
        return {case_id: RunTrace.model_validate_json(payload) for case_id, payload in rows}

    def get_all_traces(self) -> dict[str, list[object]]:
        from ..models.trace import RunTrace
        rows = self.conn.execute("SELECT run_id, trace_json FROM traces ORDER BY run_id, case_id").fetchall()
        traces: dict[str, list[object]] = {}
        for run_id, payload in rows:
            traces.setdefault(run_id, []).append(RunTrace.model_validate_json(payload))
        return traces
