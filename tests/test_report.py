from eval_harness.report import diff_runs, summarize
from eval_harness.runner import CaseResult, EvalRunReport
from eval_harness.scorers import ScoreResult


def _result(case_id, passed):
    return CaseResult(case_id, "input", "output", ScoreResult("exact_match", passed, 1.0 if passed else 0.0, ""))


def test_summarize_counts_pass_and_fail():
    report = EvalRunReport("run-1", [_result("c1", True), _result("c2", False), _result("c3", True)])
    summary = summarize(report)
    assert summary["total"] == 3
    assert summary["passed"] == 2
    assert summary["failed"] == 1
    assert summary["failed_case_ids"] == ["c2"]
    assert abs(summary["pass_rate"] - (2 / 3)) < 1e-9


def test_diff_runs_detects_regression():
    baseline = EvalRunReport("baseline", [_result("c1", True), _result("c2", True)])
    current = EvalRunReport("current", [_result("c1", True), _result("c2", False)])
    diff = diff_runs(baseline, current)
    assert diff.regressions == ["c2"]
    assert diff.still_passing == ["c1"]
    assert diff.has_regressions is True


def test_diff_runs_detects_fix():
    baseline = EvalRunReport("baseline", [_result("c1", False)])
    current = EvalRunReport("current", [_result("c1", True)])
    diff = diff_runs(baseline, current)
    assert diff.fixes == ["c1"]
    assert diff.has_regressions is False


def test_diff_runs_flags_cases_only_in_one_run():
    baseline = EvalRunReport("baseline", [_result("c1", True)])
    current = EvalRunReport("current", [_result("c2", True)])
    diff = diff_runs(baseline, current)
    assert diff.only_in_baseline == ["c1"]
    assert diff.only_in_current == ["c2"]
