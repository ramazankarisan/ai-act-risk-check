"""Tests for scripts/check_extraction.py and its check file (no LLM call)."""

import importlib

import pytest
from test_extractor import FakeLLM, answer_with, fact

from ai_act_check.facts import Answer, ExtractedFacts, Fact
from evals.schema import GOLDEN_V0_PATH, load_golden

# Loaded at runtime: `scripts/` has no `__init__.py`, so mypy cannot follow a plain import.
script = importlib.import_module("scripts.check_extraction")


def test_check_file_is_valid_and_separate_from_the_golden_set() -> None:
    checks = script.load_checks()
    ids = [check.id for check in checks]
    golden = {case.description for case in load_golden(GOLDEN_V0_PATH)}

    assert len(ids) == len(set(ids))
    assert not golden & {check.description for check in checks}
    for check in checks:
        assert ExtractedFacts.model_fields[check.field].annotation == Fact[Answer]


def test_influences_decisions_has_examples_and_near_misses() -> None:
    expected = [c.is_true for c in script.load_checks() if c.field == "influences_decisions"]

    assert expected.count(True) >= 2
    assert expected.count(False) >= 2


@pytest.mark.parametrize(
    ("answer", "is_true", "passed"),
    [
        ("true", True, True),
        ("unknown", True, False),
        ("false", True, False),
        ("true", False, False),
        ("unknown", False, True),
        ("false", False, True),
    ],
)
def test_main_exits_with_1_only_if_a_check_fails(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    answer: str,
    is_true: bool,
    passed: bool,
) -> None:
    check = script.ExtractionCheck(
        id="x", description="Some text", field="influences_decisions", is_true=is_true
    )
    llm = FakeLLM(answer_with(influences_decisions=fact(answer)))
    monkeypatch.setattr(script, "load_checks", lambda: [check])
    monkeypatch.setattr(script, "make_llm", lambda provider: (llm, "dep-x"))

    if passed:
        script.main(["--runs", "2"])
    else:
        with pytest.raises(SystemExit) as stop:
            script.main(["--runs", "2"])
        assert stop.value.code == 1

    assert f"{2 if passed else 0} of 2 passed" in capsys.readouterr().out


def test_main_rejects_zero_runs() -> None:
    with pytest.raises(SystemExit):
        script.main(["--runs", "0"])
