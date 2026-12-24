"""Harness de avaliacao de prompts/LLM com scorers, deteccao de regressao e persistencia."""

from .cases import EvalCase, load_cases_from_jsonl
from .providers import EchoProvider, ModelProvider, RuleBasedProvider
from .report import RegressionDiff, diff_runs, summarize
from .runner import CaseResult, EvalRunner, EvalRunReport
from .scorers import SCORERS, ScoreResult
from .storage import EvalRunRepository

__all__ = [
    "EvalCase", "load_cases_from_jsonl",
    "EchoProvider", "ModelProvider", "RuleBasedProvider",
    "RegressionDiff", "diff_runs", "summarize",
    "CaseResult", "EvalRunner", "EvalRunReport",
    "SCORERS", "ScoreResult",
    "EvalRunRepository",
]
