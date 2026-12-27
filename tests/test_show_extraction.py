"""Tests for scripts/show_extraction.py (no LLM call)."""

import importlib

import pytest
from test_extractor import GOOD_ANSWER, FakeLLM, fact

from ai_act_check.facts import ExtractedFacts
from evals.schema import GOLDEN_V0_PATH, load_golden

# Loaded at runtime: `scripts/` has no `__init__.py`, so mypy cannot follow a plain import.
script = importlib.import_module("scripts.show_extraction")


def test_format_facts_shows_value_confidence_and_quote() -> None:
    domains = [fact("biometrics", "face scan"), fact("employment", "at work")]
    text = script.format_facts(ExtractedFacts.model_validate({**GOOD_ANSWER, "domains": domains}))

    assert 'users: reception staff  (confidence 0.90)\n    "reception staff read' in text
    assert "infers_emotions: unknown  (confidence 0.90)\nin_workplace_or_education" in text
    assert 'domains: biometrics  (confidence 0.90)\n    "face scan"\ndomains: employment' in text


def test_main_prints_the_facts_of_the_case(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    golden = load_golden(GOLDEN_V0_PATH)[0]
    case = golden.model_copy(
        update={"id": "case-x", "description": "Reception staff read the chat logs."}
    )
    monkeypatch.setattr(script, "load_golden", lambda path: [case])
    monkeypatch.setattr(script, "make_llm", lambda provider: (FakeLLM(GOOD_ANSWER), "dep-x"))

    script.main(["case-x"])

    output = capsys.readouterr().out
    assert "case-x on foundry (dep-x)" in output
    assert "Reception staff read the chat logs." in output
    assert "users: reception staff  (confidence 0.90)" in output  # quote is in the description
    assert "purpose: answer patients' questions  (confidence 0.00)" in output  # quote is not


def test_main_does_not_hide_a_broken_golden_file(monkeypatch: pytest.MonkeyPatch) -> None:
    def broken(path: object) -> None:
        raise ValueError("golden file is broken")

    monkeypatch.setattr(script, "load_golden", broken)

    with pytest.raises(ValueError, match="golden file is broken"):
        script.main(["case-x"])


def test_main_unknown_case_lists_the_known_ids(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        script.main(["no-such-case"])

    assert "high_risk-001" in capsys.readouterr().err
