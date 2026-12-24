import pytest

from eval_harness.cases import EvalCase, load_cases_from_jsonl


def test_load_cases_from_jsonl(tmp_path):
    path = tmp_path / "cases.jsonl"
    path.write_text(
        '{"case_id": "c1", "input": "ola", "expected": "ola", "scorer": "exact_match"}\n'
        '\n'
        '{"case_id": "c2", "input": "tchau", "expected": ["tchau"], "scorer": "contains_keywords"}\n',
        encoding="utf-8",
    )
    cases = load_cases_from_jsonl(str(path))
    assert len(cases) == 2
    assert cases[0] == EvalCase("c1", "ola", "ola", "exact_match", {})
    assert cases[1].scorer == "contains_keywords"


def test_load_cases_rejects_invalid_json(tmp_path):
    path = tmp_path / "bad.jsonl"
    path.write_text("isso nao e json\n", encoding="utf-8")
    with pytest.raises(ValueError, match="nao e JSON valido"):
        load_cases_from_jsonl(str(path))


def test_load_cases_rejects_missing_fields(tmp_path):
    path = tmp_path / "missing.jsonl"
    path.write_text('{"case_id": "c1", "input": "x"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="faltando campos"):
        load_cases_from_jsonl(str(path))
