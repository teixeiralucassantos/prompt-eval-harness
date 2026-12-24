"""Carregamento de casos de avaliacao a partir de JSONL."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    input: str
    expected: Any
    scorer: str
    scorer_args: dict = field(default_factory=dict)


def load_cases_from_jsonl(path: str) -> list[EvalCase]:
    cases = []
    with open(path, encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                raw = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"linha {line_number} de {path} nao e JSON valido: {exc}") from exc
            missing = {"case_id", "input", "expected", "scorer"} - raw.keys()
            if missing:
                raise ValueError(f"linha {line_number} de {path} esta faltando campos: {sorted(missing)}")
            cases.append(EvalCase(
                case_id=raw["case_id"],
                input=raw["input"],
                expected=raw["expected"],
                scorer=raw["scorer"],
                scorer_args=raw.get("scorer_args", {}),
            ))
    return cases
