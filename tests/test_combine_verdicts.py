"""Tests that define the behaviour of `combine_verdicts`."""

import pytest

from ai_act_check.verdicts import Decision, PossibleClass, Verdict, VerdictClass, combine_verdicts

# While combine_verdicts is a stub, its NotImplementedError counts as an expected failure. A
# wrong result still fails. Remove this mark when combine_verdicts is implemented.
pytestmark = pytest.mark.xfail(raises=NotImplementedError, strict=False, reason="stub")

PROHIBITED = PossibleClass.PROHIBITED
HIGH_RISK = PossibleClass.HIGH_RISK
TRANSPARENCY = PossibleClass.TRANSPARENCY


def verdict(criterion_id: str, risk_class: str, could_be: PossibleClass | None = None) -> Verdict:
    """Build a checked verdict."""
    return Verdict(
        criterion_id=criterion_id,
        risk_class=VerdictClass(risk_class),
        could_be=could_be,
        citations=["art-6-2"],
        reason="Why.",
    )


def unclear(criterion_id: str, could_be: PossibleClass) -> Verdict:
    return verdict(criterion_id, "unclear", could_be)


def decision(risk_class: str, *caused_by: str) -> Decision:
    """Build the expected decision; only an unclear one needs a review."""
    return Decision.model_validate(
        {
            "risk_class": risk_class,
            "needs_review": risk_class == "unclear",
            "caused_by": list(caused_by),
        }
    )


@pytest.mark.parametrize(
    ("classes", "expected"),
    [
        (["prohibited"], "prohibited"),
        (["high_risk"], "high_risk"),
        (["transparency"], "transparency"),
        (["transparency", "high_risk", "prohibited"], "prohibited"),
        (["prohibited", "high_risk", "transparency"], "prohibited"),
        (["transparency", "high_risk"], "high_risk"),
        (["high_risk", "transparency"], "high_risk"),
        (["none", "transparency", "none"], "transparency"),
        (["high_risk", "high_risk"], "high_risk"),
    ],
)
def test_the_most_severe_class_wins_in_any_order(classes: list[str], expected: str) -> None:
    verdicts = [verdict(f"rule-{number}", name) for number, name in enumerate(classes)]

    assert combine_verdicts(verdicts) == decision(expected)


@pytest.mark.parametrize("classes", [[], ["none"], ["none", "none"]])
def test_without_a_class_the_result_is_minimal(classes: list[str]) -> None:
    verdicts = [verdict(f"rule-{number}", name) for number, name in enumerate(classes)]

    assert combine_verdicts(verdicts) == decision("minimal")


@pytest.mark.parametrize(
    ("known", "could_be", "expected"),
    [
        # Could be more severe: a human decides.
        ("high_risk", PROHIBITED, "unclear"),
        ("transparency", PROHIBITED, "unclear"),
        ("transparency", HIGH_RISK, "unclear"),
        ("none", PROHIBITED, "unclear"),
        ("none", HIGH_RISK, "unclear"),
        ("none", TRANSPARENCY, "unclear"),
        # Could be equal or less severe: the answer would not change.
        ("prohibited", PROHIBITED, "prohibited"),
        ("prohibited", HIGH_RISK, "prohibited"),
        ("prohibited", TRANSPARENCY, "prohibited"),
        ("high_risk", HIGH_RISK, "high_risk"),
        ("high_risk", TRANSPARENCY, "high_risk"),
        ("transparency", TRANSPARENCY, "transparency"),
    ],
)
def test_an_unclear_verdict_counts_only_if_it_could_be_more_severe(
    known: str, could_be: PossibleClass, expected: str
) -> None:
    clear, open_question = verdict("clear", known), unclear("open", could_be)
    result = decision(expected, "open") if expected == "unclear" else decision(expected)

    assert combine_verdicts([clear, open_question]) == result
    assert combine_verdicts([open_question, clear]) == result


def test_a_single_unclear_verdict_is_unclear() -> None:
    assert combine_verdicts([unclear("a", TRANSPARENCY)]) == decision("unclear", "a")


def test_caused_by_lists_only_the_verdicts_that_could_be_more_severe() -> None:
    verdicts = [
        unclear("second", PROHIBITED),
        verdict("known", "high_risk"),
        unclear("equal", HIGH_RISK),
        unclear("less", TRANSPARENCY),
        unclear("first", PROHIBITED),
    ]

    assert combine_verdicts(verdicts) == decision("unclear", "second", "first")
