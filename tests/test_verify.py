"""Tests for the code check of the judge's verdicts."""

import pytest
from test_targeted_retrieval import make_chunk

from ai_act_check.judge import JudgeGroup
from ai_act_check.verdicts import PossibleClass, Verdict, VerdictClass
from ai_act_check.verify import verify_verdicts

GROUPS = [
    JudgeGroup("emotions", [make_chunk("art-5-1-f"), make_chunk("rec-18")]),
    JudgeGroup("other", [make_chunk("art-95-1")]),
]
NOTHING_FOUND = Verdict(
    criterion_id="other", risk_class=VerdictClass.NONE, could_be=None, citations=[], reason="No."
)


def verdict(
    risk_class: str,
    *citations: str,
    could_be: PossibleClass | None = None,
    criterion_id: str = "emotions",
) -> Verdict:
    return Verdict(
        criterion_id=criterion_id,
        risk_class=VerdictClass(risk_class),
        could_be=could_be,
        citations=list(citations),
        reason="Why.",
    )


def test_a_good_answer_stays_unchanged() -> None:
    verdicts = [verdict("prohibited", "art-5-1-f", "rec-18"), NOTHING_FOUND]

    result = verify_verdicts(verdicts, GROUPS)

    assert result.verdicts == verdicts
    assert result.removed_citations == {}
    assert result.missing_verdicts == result.missing_could_be == []
    assert result.double_verdicts == result.unknown_groups == []


def test_invented_citations_are_removed_and_listed() -> None:
    result = verify_verdicts([verdict("prohibited", "art-99", "art-5-1-f"), NOTHING_FOUND], GROUPS)

    assert result.verdicts[0] == verdict("prohibited", "art-5-1-f")
    assert result.removed_citations == {"emotions": ["art-99"]}


def test_a_group_may_cite_a_provision_of_another_group() -> None:
    result = verify_verdicts([verdict("prohibited", "art-95-1"), NOTHING_FOUND], GROUPS)

    assert result.verdicts[0].citations == ["art-95-1"]
    assert result.removed_citations == {}


@pytest.mark.parametrize("citations", [[], ["art-99"]])
@pytest.mark.parametrize("could_be", list(PossibleClass))
def test_a_class_without_a_valid_citation_becomes_unclear(
    could_be: PossibleClass, citations: list[str]
) -> None:
    result = verify_verdicts([verdict(could_be.value, *citations), NOTHING_FOUND], GROUPS)

    assert result.verdicts[0] == verdict("unclear", could_be=could_be)
    assert result.missing_could_be == []  # the judge did not forget it


def test_none_needs_no_citation() -> None:
    result = verify_verdicts([verdict("none", "art-99"), NOTHING_FOUND], GROUPS)

    assert result.verdicts[0] == verdict("none")


@pytest.mark.parametrize("citations", [[], ["art-5-1-f"]])
def test_an_unclear_verdict_keeps_its_could_be(citations: list[str]) -> None:
    answer = verdict("unclear", *citations, could_be=PossibleClass.TRANSPARENCY)

    assert verify_verdicts([answer, NOTHING_FOUND], GROUPS).verdicts[0] == answer


def test_an_unclear_verdict_without_could_be_counts_as_prohibited() -> None:
    result = verify_verdicts([verdict("unclear", "rec-18"), NOTHING_FOUND], GROUPS)

    assert result.verdicts[0] == verdict("unclear", "rec-18", could_be=PossibleClass.PROHIBITED)
    assert result.missing_could_be == ["emotions"]


def test_could_be_is_removed_from_a_clear_verdict() -> None:
    answer = verdict("transparency", "rec-18", could_be=PossibleClass.PROHIBITED)

    result = verify_verdicts([answer, NOTHING_FOUND], GROUPS)

    assert result.verdicts[0] == verdict("transparency", "rec-18")


def test_a_group_without_a_verdict_counts_as_could_be_prohibited() -> None:
    result = verify_verdicts([verdict("none")], GROUPS)

    assert [v.criterion_id for v in result.verdicts] == ["emotions", "other"]
    assert result.verdicts[1].risk_class == VerdictClass.UNCLEAR
    assert result.verdicts[1].could_be == PossibleClass.PROHIBITED
    assert result.missing_verdicts == ["other"]
    assert result.missing_could_be == []


def test_a_verdict_for_an_unknown_group_is_dropped() -> None:
    invented = verdict("prohibited", "art-5-1-f", criterion_id="invented")

    result = verify_verdicts([invented, verdict("none"), NOTHING_FOUND], GROUPS)

    assert [v.criterion_id for v in result.verdicts] == ["emotions", "other"]
    assert result.unknown_groups == ["invented"]


def test_verdicts_follow_the_order_of_the_groups_and_doubles_are_kept() -> None:
    first, second = verdict("none"), verdict("prohibited", "art-5-1-f")

    result = verify_verdicts([NOTHING_FOUND, first, second], GROUPS)

    assert result.verdicts == [first, second, NOTHING_FOUND]
    assert result.double_verdicts == ["emotions"]


def test_invented_citations_of_double_verdicts_are_all_listed() -> None:
    answers = [verdict("prohibited", "art-98"), verdict("none", "art-99"), NOTHING_FOUND]

    assert verify_verdicts(answers, GROUPS).removed_citations == {"emotions": ["art-98", "art-99"]}
