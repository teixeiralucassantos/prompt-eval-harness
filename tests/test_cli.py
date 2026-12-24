import json

from eval_harness.cli import run_cli


def _write_cases(path, lines):
    path.write_text("\n".join(lines), encoding="utf-8")


def test_cli_runs_and_reports_summary(tmp_path, capsys):
    cases_path = tmp_path / "cases.jsonl"
    _write_cases(cases_path, [
        '{"case_id": "c1", "input": "ola mundo", "expected": "ola mundo", "scorer": "exact_match"}',
        '{"case_id": "c2", "input": "x", "expected": "y", "scorer": "exact_match"}',
    ])
    db_path = tmp_path / "evals.db"

    exit_code = run_cli(["--cases", str(cases_path), "--provider", "echo", "--run-id", "run-1", "--db", str(db_path)])
    assert exit_code == 1  # nem todos os casos passaram

    captured = capsys.readouterr()
    output = json.loads(captured.out)
    assert output["summary"]["total"] == 2
    assert output["summary"]["passed"] == 1
    assert output["summary"]["failed_case_ids"] == ["c2"]


def test_cli_detects_regression_against_previous_run(tmp_path, capsys):
    db_path = tmp_path / "evals.db"

    baseline_cases = tmp_path / "baseline.jsonl"
    _write_cases(baseline_cases, [
        '{"case_id": "c1", "input": "ola", "expected": "ola", "scorer": "exact_match"}',
    ])
    run_cli(["--cases", str(baseline_cases), "--provider", "echo", "--run-id", "baseline", "--db", str(db_path)])
    capsys.readouterr()  # descarta a saida da execucao baseline

    regressed_cases = tmp_path / "regressed.jsonl"
    _write_cases(regressed_cases, [
        '{"case_id": "c1", "input": "ola", "expected": "algo-diferente", "scorer": "exact_match"}',
    ])
    exit_code = run_cli([
        "--cases", str(regressed_cases), "--provider", "echo", "--run-id", "current",
        "--db", str(db_path), "--compare-to", "baseline",
    ])
    assert exit_code == 3

    captured = capsys.readouterr()
    output = json.loads(captured.out)
    assert output["comparison"]["has_regressions"] is True
    assert output["comparison"]["regressions"] == ["c1"]


def test_cli_with_greeting_bot_provider(tmp_path, capsys):
    cases_path = tmp_path / "cases.jsonl"
    _write_cases(cases_path, [
        '{"case_id": "c1", "input": "ola, bom dia", "expected": ["ajudar"], "scorer": "contains_keywords"}',
    ])
    db_path = tmp_path / "evals.db"
    exit_code = run_cli([
        "--cases", str(cases_path), "--provider", "greeting-bot", "--run-id", "run-1", "--db", str(db_path),
    ])
    assert exit_code == 0
