import pytest

from eval_harness.runner import CaseResult, EvalRunReport
from eval_harness.scorers import ScoreResult
from eval_harness.storage import EvalRunRepository, RunNotFoundError


def _report(run_id):
    return EvalRunReport(run_id, [
        CaseResult("c1", "input1", "output1", ScoreResult("exact_match", True, 1.0, "ok")),
        CaseResult("c2", "input2", "output2", ScoreResult("exact_match", False, 0.0, "falhou")),
    ])


def test_save_and_load_run_round_trips():
    repo = EvalRunRepository(":memory:")
    repo.save_run(_report("run-1"))
    loaded = repo.load_run("run-1")
    assert loaded.run_id == "run-1"
    assert len(loaded.results) == 2
    assert loaded.results[0].score.passed is True
    assert loaded.results[1].score.details == "falhou"


def test_load_unknown_run_raises():
    repo = EvalRunRepository(":memory:")
    with pytest.raises(RunNotFoundError):
        repo.load_run("nao-existe")


def test_list_run_ids_returns_all_saved_runs():
    repo = EvalRunRepository(":memory:")
    repo.save_run(_report("run-1"))
    repo.save_run(_report("run-2"))
    assert set(repo.list_run_ids()) == {"run-1", "run-2"}
