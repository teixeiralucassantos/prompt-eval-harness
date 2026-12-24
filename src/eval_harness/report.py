"""Resumo de uma execucao e deteccao de regressao entre duas execucoes."""
from __future__ import annotations

from dataclasses import dataclass, field

from .runner import EvalRunReport


def summarize(report: EvalRunReport) -> dict:
    return {
        "run_id": report.run_id,
        "total": len(report.results),
        "passed": sum(1 for r in report.results if r.score.passed),
        "failed": sum(1 for r in report.results if not r.score.passed),
        "pass_rate": report.pass_rate,
        "failed_case_ids": report.failed_case_ids(),
    }


@dataclass
class RegressionDiff:
    regressions: list[str] = field(default_factory=list)   # passava, agora falha
    fixes: list[str] = field(default_factory=list)          # falhava, agora passa
    still_passing: list[str] = field(default_factory=list)
    still_failing: list[str] = field(default_factory=list)
    only_in_baseline: list[str] = field(default_factory=list)
    only_in_current: list[str] = field(default_factory=list)

    @property
    def has_regressions(self) -> bool:
        return len(self.regressions) > 0


def diff_runs(baseline: EvalRunReport, current: EvalRunReport) -> RegressionDiff:
    baseline_by_id = {r.case_id: r for r in baseline.results}
    current_by_id = {r.case_id: r for r in current.results}

    diff = RegressionDiff()
    for case_id, baseline_result in baseline_by_id.items():
        current_result = current_by_id.get(case_id)
        if current_result is None:
            diff.only_in_baseline.append(case_id)
            continue
        if baseline_result.score.passed and not current_result.score.passed:
            diff.regressions.append(case_id)
        elif not baseline_result.score.passed and current_result.score.passed:
            diff.fixes.append(case_id)
        elif baseline_result.score.passed:
            diff.still_passing.append(case_id)
        else:
            diff.still_failing.append(case_id)

    diff.only_in_current = [cid for cid in current_by_id if cid not in baseline_by_id]
    return diff
