"""Orquestra a execucao: para cada caso, chama o provider e aplica o
scorer configurado naquele caso.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .cases import EvalCase
from .providers import ModelProvider
from .scorers import SCORERS, ScoreResult


@dataclass(frozen=True)
class CaseResult:
    case_id: str
    input: str
    output: str
    score: ScoreResult


@dataclass
class EvalRunReport:
    run_id: str
    results: list[CaseResult] = field(default_factory=list)

    @property
    def pass_rate(self) -> float:
        if not self.results:
            return 0.0
        return sum(1 for r in self.results if r.score.passed) / len(self.results)

    def failed_case_ids(self) -> list[str]:
        return [r.case_id for r in self.results if not r.score.passed]


class UnknownScorerError(ValueError):
    pass


class EvalRunner:
    def __init__(self, provider: ModelProvider, scorer_registry: dict | None = None):
        self._provider = provider
        self._scorers = scorer_registry or SCORERS

    def run(self, cases: list[EvalCase], run_id: str) -> EvalRunReport:
        results = []
        for case in cases:
            scorer_fn = self._scorers.get(case.scorer)
            if scorer_fn is None:
                raise UnknownScorerError(f"scorer desconhecido: '{case.scorer}' (caso {case.case_id})")
            output = self._provider.generate(case.input)
            score = scorer_fn(output, case.expected, **case.scorer_args)
            results.append(CaseResult(case.case_id, case.input, output, score))
        return EvalRunReport(run_id=run_id, results=results)
