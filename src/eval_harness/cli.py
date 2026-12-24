"""CLI: roda casos de um JSONL contra um provider, salva o resultado e
opcionalmente compara com uma execucao anterior para detectar regressao.
"""
from __future__ import annotations

import argparse
import json
import sys

from .cases import load_cases_from_jsonl
from .providers import EchoProvider, RuleBasedProvider
from .report import diff_runs, summarize
from .runner import EvalRunner
from .storage import EvalRunRepository, RunNotFoundError

_BUILTIN_PROVIDERS = {
    "echo": lambda: EchoProvider(),
    "greeting-bot": lambda: RuleBasedProvider(
        rules=[
            (r"\bol[aá]\b|\boi\b", "Ola! Como posso ajudar?"),
            (r"\btchau\b|\baté logo\b", "Ate logo!"),
        ],
        default_response="Desculpe, nao entendi.",
    ),
}


def run_cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Harness de avaliacao de prompts/LLM")
    parser.add_argument("--cases", required=True, help="arquivo JSONL com os casos de teste")
    parser.add_argument("--provider", choices=list(_BUILTIN_PROVIDERS), default="echo")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--db", default=":memory:")
    parser.add_argument("--compare-to", default=None, help="run_id de uma execucao anterior salva")
    args = parser.parse_args(argv)

    cases = load_cases_from_jsonl(args.cases)
    provider = _BUILTIN_PROVIDERS[args.provider]()
    runner = EvalRunner(provider)
    report = runner.run(cases, args.run_id)

    repository = EvalRunRepository(args.db)
    repository.save_run(report)

    output: dict = {"summary": summarize(report)}

    if args.compare_to:
        try:
            baseline = repository.load_run(args.compare_to)
        except RunNotFoundError:
            output["comparison_error"] = f"run_id '{args.compare_to}' nao encontrado"
        else:
            diff = diff_runs(baseline, report)
            output["comparison"] = {
                "regressions": diff.regressions,
                "fixes": diff.fixes,
                "has_regressions": diff.has_regressions,
            }

    print(json.dumps(output, ensure_ascii=False, indent=2))

    if output.get("comparison", {}).get("has_regressions"):
        return 3
    return 0 if report.pass_rate == 1.0 else 1


def main() -> None:
    sys.exit(run_cli())


if __name__ == "__main__":
    main()
