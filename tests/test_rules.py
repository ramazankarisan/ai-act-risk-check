"""Tests that define the behaviour of `match_criteria`.

They use small criteria of their own, so a review of criteria_map.yaml cannot break them.
Notation: `TRUE` is a proven answer, `TRUE_0` the same answer with confidence 0.
"""

import pytest

from ai_act_check.facts import ExtractedFacts
from ai_act_check.rules import Criterion, CriterionMatch, match_criteria

type RawFact = tuple[str, float]  # value and confidence

TRUE: RawFact = ("true", 0.9)
TRUE_0: RawFact = ("true", 0.0)
FALSE: RawFact = ("false", 0.9)
FALSE_0: RawFact = ("false", 0.0)
UNKNOWN: RawFact = ("unknown", 1.0)
UNKNOWN_0: RawFact = ("unknown", 0.0)


def make_facts(domains: list[RawFact] | None = None, **answers: RawFact) -> ExtractedFacts:
    """Build facts where everything is unknown except the given fields."""
    raw: dict[str, object] = {
        name: as_fact(answers.get(name, UNKNOWN)) for name in ExtractedFacts.model_fields
    }
    raw["domains"] = [as_fact(domain) for domain in domains or [UNKNOWN]]
    return ExtractedFacts.model_validate(raw)


def as_fact(raw: RawFact) -> dict[str, object]:
    """Return one fact as a dict; the matching does not look at the evidence."""
    value, confidence = raw
    return {"value": value, "confidence": confidence, "evidence": ""}


def make_criterion(criterion_id: str, main: str, *chunks: str, **when: str) -> Criterion:
    """Build one criterion from its main condition, its chunks and all its conditions."""
    return Criterion(
        id=criterion_id,
        when=when,
        main=main,
        search_phrase=f"phrase of {criterion_id}",
        search_phrase_status="draft",
        check_chunks=list(chunks),
        source="test",
        review_status="draft",
    )


CHATBOT = make_criterion(
    "chatbot", "interacts_with_people", "art-50-1", interacts_with_people="true"
)
EMOTIONS_AT_WORK = make_criterion(
    "emotions-at-work",
    "infers_emotions",
    "art-5-1-f",
    "rec-18",
    infers_emotions="true",
    in_workplace_or_education="true",
)
EMPLOYMENT = make_criterion("employment", "domains", "anx-III-4-a", domains="employment")


def status_of(facts: ExtractedFacts, criterion: Criterion) -> str | None:
    """Return the status of the only criterion, or None if it does not match."""
    matches = match_criteria(facts, [criterion])
    assert len(matches) <= 1
    return matches[0].status.value if matches else None


@pytest.mark.parametrize(
    ("answer", "expected"),
    [
        (TRUE, "triggered"),
        (TRUE_0, "possible"),
        (UNKNOWN, None),
        (UNKNOWN_0, None),
        (FALSE, None),
        (FALSE_0, None),  # unknown, not "not met"; see the next test
    ],
)
def test_one_condition(answer: RawFact, expected: str | None) -> None:
    assert status_of(make_facts(interacts_with_people=answer), CHATBOT) == expected


@pytest.mark.parametrize(
    ("emotions", "workplace", "expected"),
    [
        (TRUE, TRUE, "triggered"),
        (TRUE, UNKNOWN, "possible"),
        (TRUE, UNKNOWN_0, "possible"),
        (TRUE, TRUE_0, "possible"),
        (TRUE_0, TRUE_0, "possible"),
        (TRUE_0, UNKNOWN, "possible"),
        (TRUE_0, TRUE, "possible"),
        (TRUE, FALSE_0, "possible"),  # "false" without evidence rules nothing out
        (UNKNOWN, TRUE, None),  # the main condition is unknown, e.g. CV ranking
        (UNKNOWN, TRUE_0, None),
        (FALSE_0, TRUE, None),  # "false" without evidence is unknown as well
        (TRUE, FALSE, None),
        (FALSE, TRUE, None),
        (TRUE_0, FALSE, None),
        (FALSE, UNKNOWN, None),
        (FALSE, FALSE, None),
        (UNKNOWN, UNKNOWN, None),
        (UNKNOWN, FALSE_0, None),
    ],
)
def test_two_conditions_with_emotions_as_main(
    emotions: RawFact, workplace: RawFact, expected: str | None
) -> None:
    facts = make_facts(infers_emotions=emotions, in_workplace_or_education=workplace)

    assert status_of(facts, EMOTIONS_AT_WORK) == expected


@pytest.mark.parametrize(
    ("main", "expected"), [("infers_emotions", "possible"), ("in_workplace_or_education", None)]
)
def test_the_main_field_decides_and_not_the_order(main: str, expected: str | None) -> None:
    criterion = EMOTIONS_AT_WORK.model_copy(update={"main": main})

    assert status_of(make_facts(infers_emotions=TRUE), criterion) == expected


def test_unclear_002_with_an_unproven_workplace_is_possible() -> None:
    # Seen in a real run: the workplace answer was right, but its quote was invented.
    facts = make_facts(
        domains=[("biometrics", 0.99), ("employment", 0.9)],
        uses_biometrics=("true", 0.99),
        infers_emotions=("true", 1.0),
        in_workplace_or_education=("true", 0.0),
    )

    assert status_of(facts, EMOTIONS_AT_WORK) == "possible"


def test_there_is_no_other_confidence_threshold() -> None:
    barely_true = make_facts(infers_emotions=("true", 0.01), in_workplace_or_education=TRUE)
    barely_false = make_facts(infers_emotions=("false", 0.01), in_workplace_or_education=TRUE)

    assert status_of(barely_true, EMOTIONS_AT_WORK) == "triggered"
    assert status_of(barely_false, EMOTIONS_AT_WORK) is None


@pytest.mark.parametrize(
    ("domains", "expected"),
    [
        ([("employment", 0.9)], "triggered"),
        ([("biometrics", 0.9), ("employment", 0.9)], "triggered"),
        ([("biometrics", 0.0), ("employment", 0.9)], "triggered"),
        ([("employment", 0.0)], "possible"),
        ([("biometrics", 0.9), ("employment", 0.0)], "possible"),
        ([("employment", 0.0), ("employment", 0.9)], "triggered"),  # one proven entry is enough
        ([("biometrics", 0.9)], None),
        ([("other", 0.9)], None),
        ([UNKNOWN], None),
        ([("biometrics", 0.0)], None),
    ],
)
def test_domains_match_if_the_list_contains_the_value(
    domains: list[RawFact], expected: str | None
) -> None:
    assert status_of(make_facts(domains=domains), EMPLOYMENT) == expected


@pytest.mark.parametrize(
    ("domains", "expected"),
    [
        ([UNKNOWN], "possible"),
        ([("education", 0.0)], "possible"),  # a different area without evidence is unknown
        ([("education", 0.9)], None),  # a different area with evidence is not met
        ([("other", 0.9)], None),  # "none of the areas" with evidence is not met either
    ],
)
def test_domains_together_with_a_met_condition(
    domains: list[RawFact], expected: str | None
) -> None:
    criterion = make_criterion(
        "biometrics-at-work",
        "uses_biometrics",
        "anx-III-4-b",
        uses_biometrics="true",
        domains="employment",
    )

    assert status_of(make_facts(domains=domains, uses_biometrics=TRUE), criterion) == expected


def test_a_criterion_can_ask_for_false() -> None:
    criterion = make_criterion(
        "no-chatbot", "interacts_with_people", "art-95-1", interacts_with_people="false"
    )

    assert status_of(make_facts(interacts_with_people=FALSE), criterion) == "triggered"
    assert status_of(make_facts(interacts_with_people=FALSE_0), criterion) == "possible"
    assert status_of(make_facts(interacts_with_people=TRUE), criterion) is None


@pytest.mark.parametrize(("workplace", "status"), [(TRUE, "triggered"), (UNKNOWN, "possible")])
def test_a_match_returns_id_status_and_all_chunks(workplace: RawFact, status: str) -> None:
    facts = make_facts(infers_emotions=TRUE, in_workplace_or_education=workplace)

    assert match_criteria(facts, [EMOTIONS_AT_WORK]) == [
        CriterionMatch.model_validate(
            {
                "criterion_id": "emotions-at-work",
                "status": status,
                "search_phrase": "phrase of emotions-at-work",
                "check_chunks": ["art-5-1-f", "rec-18"],
            }
        )
    ]


def test_only_matching_criteria_are_returned_in_the_given_order() -> None:
    facts = make_facts(domains=[("employment", 0.9)], interacts_with_people=TRUE)

    matches = match_criteria(facts, [EMPLOYMENT, EMOTIONS_AT_WORK, CHATBOT])
    reverse = match_criteria(facts, [CHATBOT, EMOTIONS_AT_WORK, EMPLOYMENT])

    assert [match.criterion_id for match in matches] == ["employment", "chatbot"]
    assert [match.criterion_id for match in reverse] == ["chatbot", "employment"]


def test_no_criteria_give_no_matches() -> None:
    assert match_criteria(make_facts(interacts_with_people=TRUE), []) == []
