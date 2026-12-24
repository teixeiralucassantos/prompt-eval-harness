"""Metricas de avaliacao: cada scorer recebe a saida real e o valor
esperado, e devolve um veredito (passou/nao) com um score numerico e uma
explicacao legivel.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ScoreResult:
    scorer_name: str
    passed: bool
    score: float
    details: str


def exact_match(output: str, expected: Any, **_: Any) -> ScoreResult:
    passed = output == expected
    return ScoreResult("exact_match", passed, 1.0 if passed else 0.0,
                        "igual" if passed else f"esperado {expected!r}, obtido {output!r}")


def contains_keywords(output: str, expected: Any, keywords: list[str] | None = None, **_: Any) -> ScoreResult:
    keywords = keywords if keywords is not None else (expected if isinstance(expected, list) else [expected])
    output_lower = output.lower()
    missing = [k for k in keywords if k.lower() not in output_lower]
    passed = not missing
    score = (len(keywords) - len(missing)) / len(keywords) if keywords else 1.0
    details = "todas as palavras-chave presentes" if passed else f"faltando: {missing}"
    return ScoreResult("contains_keywords", passed, score, details)


def regex_match(output: str, expected: Any, pattern: str | None = None, **_: Any) -> ScoreResult:
    pattern = pattern or expected
    matched = re.search(pattern, output) is not None
    return ScoreResult("regex_match", matched, 1.0 if matched else 0.0,
                        f"padrao '{pattern}' {'encontrado' if matched else 'nao encontrado'} em {output!r}")


def levenshtein_distance(a: str, b: str) -> int:
    """Distancia de edicao (insercao/remocao/substituicao) via programacao dinamica."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)

    previous_row = list(range(len(b) + 1))
    for i, char_a in enumerate(a, start=1):
        current_row = [i] + [0] * len(b)
        for j, char_b in enumerate(b, start=1):
            cost = 0 if char_a == char_b else 1
            current_row[j] = min(
                previous_row[j] + 1,       # remocao
                current_row[j - 1] + 1,    # insercao
                previous_row[j - 1] + cost,  # substituicao
            )
        previous_row = current_row
    return previous_row[len(b)]


def levenshtein_similarity(output: str, expected: Any, threshold: float = 0.8, **_: Any) -> ScoreResult:
    expected_str = str(expected)
    distance = levenshtein_distance(output, expected_str)
    max_len = max(len(output), len(expected_str), 1)
    similarity = 1.0 - (distance / max_len)
    passed = similarity >= threshold
    return ScoreResult(
        "levenshtein_similarity", passed, similarity,
        f"similaridade {similarity:.2%} (limite {threshold:.2%}), distancia de edicao {distance}",
    )


_TYPE_NAMES = {"str": str, "int": int, "float": (int, float), "bool": bool, "list": list, "dict": dict}


def json_schema_match(output: str, expected: Any, schema: dict | None = None, **_: Any) -> ScoreResult:
    schema = schema or (expected if isinstance(expected, dict) else {})
    try:
        parsed = json.loads(output)
    except json.JSONDecodeError as exc:
        return ScoreResult("json_schema_match", False, 0.0, f"saida nao e JSON valido: {exc}")

    if not isinstance(parsed, dict):
        return ScoreResult("json_schema_match", False, 0.0, "JSON nao e um objeto")

    errors = []
    for field_name, type_name in schema.items():
        if field_name not in parsed:
            errors.append(f"campo '{field_name}' ausente")
            continue
        expected_type = _TYPE_NAMES.get(type_name)
        if expected_type is None:
            errors.append(f"tipo desconhecido no schema: '{type_name}'")
        elif type_name == "bool":
            if not isinstance(parsed[field_name], bool):
                errors.append(f"campo '{field_name}' deveria ser bool")
        elif type_name in ("int", "float") and isinstance(parsed[field_name], bool):
            errors.append(f"campo '{field_name}' deveria ser {type_name}")
        elif not isinstance(parsed[field_name], expected_type):
            errors.append(f"campo '{field_name}' deveria ser {type_name}")

    passed = not errors
    score = (len(schema) - len(errors)) / len(schema) if schema else 1.0
    return ScoreResult("json_schema_match", passed, max(score, 0.0),
                        "schema valido" if passed else "; ".join(errors))


SCORERS = {
    "exact_match": exact_match,
    "contains_keywords": contains_keywords,
    "regex_match": regex_match,
    "levenshtein_similarity": levenshtein_similarity,
    "json_schema_match": json_schema_match,
}
