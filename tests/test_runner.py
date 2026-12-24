import pytest

from eval_harness.cases import EvalCase
from eval_harness.providers import EchoProvider, RuleBasedProvider
from eval_harness.runner import EvalRunner, UnknownScorerError


def test_runner_scores_each_case_with_echo_provider():
    cases = [
        EvalCase("c1", "ola mundo", "ola mundo", "exact_match"),
        EvalCase("c2", "ola mundo", "outra coisa", "exact_match"),
    ]
    runner = EvalRunner(EchoProvider())
    report = runner.run(cases, run_id="run-1")

    assert report.run_id == "run-1"
    assert report.results[0].score.passed is True
    assert report.results[1].score.passed is False
    assert report.pass_rate == 0.5
    assert report.failed_case_ids() == ["c2"]


def test_runner_passes_scorer_args_through():
    cases = [EvalCase("c1", "ola, oi, tudo bem?", ["ola", "oi"], "contains_keywords")]
    runner = EvalRunner(EchoProvider())
    report = runner.run(cases, run_id="run-1")
    assert report.results[0].score.passed is True


def test_runner_with_rule_based_provider():
    provider = RuleBasedProvider(rules=[(r"ola", "Ola! Como posso ajudar?")], default_response="?")
    cases = [EvalCase("c1", "ola, tudo bem?", "ajudar", "contains_keywords")]
    report = EvalRunner(provider).run(cases, run_id="run-1")
    assert report.results[0].score.passed is True


def test_runner_raises_on_unknown_scorer():
    cases = [EvalCase("c1", "x", "x", "scorer_que_nao_existe")]
    runner = EvalRunner(EchoProvider())
    with pytest.raises(UnknownScorerError):
        runner.run(cases, run_id="run-1")


def test_empty_case_list_has_zero_pass_rate():
    report = EvalRunner(EchoProvider()).run([], run_id="run-1")
    assert report.pass_rate == 0.0
    assert report.results == []
