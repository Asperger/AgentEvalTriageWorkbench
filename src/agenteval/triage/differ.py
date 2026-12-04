from ..models.eval_result import DiffReport, DiffRow, Score


def diff_runs(baseline_run: str, candidate_run: str,
              baseline_scores: dict[str, Score], candidate_scores: dict[str, Score],
              baseline_config: dict[str, object] | None = None,
              candidate_config: dict[str, object] | None = None) -> DiffReport:
    rows: list[DiffRow] = []
    new_failures: list[str] = []
    fixed_failures: list[str] = []
    for case_id in sorted(set(baseline_scores) | set(candidate_scores)):
        base = baseline_scores.get(case_id)
        candidate = candidate_scores.get(case_id)
        base_passed = base.passed if base else False
        cand_passed = candidate.passed if candidate else False
        status = "unchanged"
        if base_passed and not cand_passed:
            status = "new_failure"; new_failures.append(case_id)
        elif not base_passed and cand_passed:
            status = "fixed"; fixed_failures.append(case_id)
        elif not base_passed and not cand_passed:
            status = "still_failing"
        rows.append(DiffRow(case_id=case_id, baseline_passed=base_passed,
                            candidate_passed=cand_passed, status=status,
                            baseline_latency_ms=base.latency_ms if base else 0,
                            candidate_latency_ms=candidate.latency_ms if candidate else 0,
                            baseline_cost_usd=base.cost_usd if base else 0,
                            candidate_cost_usd=candidate.cost_usd if candidate else 0))
    baseline_config = baseline_config or {}
    candidate_config = candidate_config or {}
    changes = {key: {"baseline": baseline_config.get(key), "candidate": candidate_config.get(key)}
               for key in sorted(set(baseline_config) | set(candidate_config))
               if baseline_config.get(key) != candidate_config.get(key)}
    return DiffReport(baseline_run=baseline_run, candidate_run=candidate_run,
                      rows=rows, new_failures=new_failures, fixed_failures=fixed_failures,
                      baseline_config=baseline_config, candidate_config=candidate_config,
                      config_changes=changes)
