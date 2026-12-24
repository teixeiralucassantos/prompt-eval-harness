import pytest

from eval_harness.scorers import (
    contains_keywords,
    exact_match,
    json_schema_match,
    levenshtein_distance,
    levenshtein_similarity,
    regex_match,
)


def test_exact_match_passes_on_identical_strings():
    assert exact_match("ola mundo", "ola mundo").passed is True


def test_exact_match_fails_on_different_strings():
    result = exact_match("ola mundo", "ola Mundo")
    assert result.passed is False
    assert "esperado" in result.details


def test_contains_keywords_passes_when_all_present_case_insensitive():
    result = contains_keywords("O CONTRATO foi Rescindido ontem", ["contrato", "rescindido"])
    assert result.passed is True
    assert result.score == 1.0


def test_contains_keywords_reports_missing_ones():
    result = contains_keywords("o contrato foi assinado", ["contrato", "rescindido"])
    assert result.passed is False
    assert "rescindido" in result.details
    assert result.score == 0.5


def test_regex_match_detects_pattern():
    result = regex_match("pedido 12345 confirmado", expected=r"pedido \d+ confirmado")
    assert result.passed is True


def test_regex_match_fails_without_pattern():
    result = regex_match("pedido confirmado", expected=r"\d{5}")
    assert result.passed is False


@pytest.mark.parametrize("a,b,expected", [
    ("", "", 0),
    ("abc", "abc", 0),
    ("abc", "", 3),
    ("kitten", "sitting", 3),
    ("gato", "pato", 1),
])
def test_levenshtein_distance_known_values(a, b, expected):
    assert levenshtein_distance(a, b) == expected


def test_levenshtein_similarity_passes_above_threshold():
    result = levenshtein_similarity("o gato correu", "o gato correu", threshold=0.9)
    assert result.passed is True
    assert result.score == 1.0


def test_levenshtein_similarity_fails_below_threshold():
    result = levenshtein_similarity("totalmente diferente", "nada a ver com isso", threshold=0.9)
    assert result.passed is False


def test_json_schema_match_passes_valid_json():
    result = json_schema_match(
        '{"nome": "Maria", "idade": 30, "ativo": true}',
        expected=None,
        schema={"nome": "str", "idade": "int", "ativo": "bool"},
    )
    assert result.passed is True


def test_json_schema_match_fails_on_missing_field():
    result = json_schema_match('{"nome": "Maria"}', expected=None, schema={"nome": "str", "idade": "int"})
    assert result.passed is False
    assert "idade" in result.details


def test_json_schema_match_fails_on_wrong_type():
    result = json_schema_match('{"idade": "trinta"}', expected=None, schema={"idade": "int"})
    assert result.passed is False


def test_json_schema_match_rejects_bool_as_int():
    # Em Python bool e subclasse de int; o validador nao pode deixar True passar como int.
    result = json_schema_match('{"idade": true}', expected=None, schema={"idade": "int"})
    assert result.passed is False


def test_json_schema_match_fails_on_invalid_json():
    result = json_schema_match("isso nao e json", expected=None, schema={"a": "str"})
    assert result.passed is False
    assert "JSON" in result.details
