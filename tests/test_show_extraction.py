"""Tests for scripts/show_extraction.py (no LLM call)."""

import importlib

import pytest
from test_extractor import GOOD_ANSWER, FakeLLM

from ai_act_check.facts import ExtractedFacts
from evals.schema import GOLDEN_V0_PATH, load_golden

# Loaded at runtime: `scripts/` has no `__init__.py`, so mypy cannot follow a plain import.
script = importlib.import_module("scripts.show_extraction")


def test_format_facts_shows_value_confidence_and_quote() -> None:
    text = script.format_facts(ExtractedFacts.model_validate(GOOD_ANSWER))

    assert 'users: reception staff  (confidence 0.90)\n    "reception staff read' in text
    assert "infers_emotions: unknown  (confidence 0.90)\ninteracts_with_people" in text


def test_main_prints_the_facts_of_the_case(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    golden = load_golden(GOLDEN_V0_PATH)[0]
    case = golden.model_copy(update={"id": "case-x", "description": "Reception staff use it."})
    monkeypatch.setattr(script, "load_golden", lambda path: [case])
    monkeypatch.setattr(script, "make_llm", lambda provider: (FakeLLM(GOOD_ANSWER), "dep-x"))

    script.main(["case-x"])

    output = capsys.readouterr().out
    assert "case-x on foundry (dep-x)" in output
    assert "Reception staff use it." in output
    assert "users: reception staff  (confidence 0.00)" in output  # quote is from another text


def test_main_unknown_case_lists_the_known_ids(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        script.main(["no-such-case"])

    assert "high_risk-001" in capsys.readouterr().err
