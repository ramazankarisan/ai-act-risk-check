"""Rules node: decides which provisions to check, from the extracted facts alone, without an LLM.

The criteria are data (`data/rules/criteria_map.yaml`); this module only matches them.
"""

from enum import StrEnum
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ai_act_check.facts import UNKNOWN, ExtractedFacts

type ReviewStatus = Literal["draft", "accepted", "changed"]


class Criterion(BaseModel):
    """One row of the criteria map: which chunks to check if its conditions match."""

    model_config = ConfigDict(extra="forbid")  # a misspelled field name is an error

    id: str
    when: dict[str, str] = Field(min_length=1)  # field of ExtractedFacts -> value
    main: str  # the condition in `when` that carries the row
    search_phrase: str = Field(min_length=1)  # wording of the law, used as a search query
    search_phrase_status: ReviewStatus
    check_chunks: list[str] = Field(min_length=1)  # corpus chunk ids
    source: str = Field(min_length=1)
    review_status: ReviewStatus

    @model_validator(mode="after")
    def _main_is_a_condition(self) -> Self:
        """Reject a `main` that is not one of the conditions, e.g. after a typo."""
        if self.main not in self.when:
            raise ValueError(f"main {self.main!r} is not in 'when': {sorted(self.when)}")
        return self


class MatchStatus(StrEnum):
    """How sure a match is."""

    TRIGGERED = "triggered"  # every condition is proven
    POSSIBLE = "possible"  # the main condition matches, none is ruled out


class CriterionMatch(BaseModel):
    """A criterion that matches the facts, with the chunks to check."""

    criterion_id: str
    status: MatchStatus
    search_phrase: str
    check_chunks: list[str]


class ConditionState(StrEnum):
    """What the facts say about one condition of a criterion."""

    MET = "met"
    UNPROVEN = "unproven"
    UNKNOWN = "unknown"
    NOT_MET = "not_met"


def check_value(value: str, confidence: float, wanted: str) -> ConditionState:
    """Compare one extracted value with the value that a condition asks for."""
    if value == UNKNOWN:
        return ConditionState.UNKNOWN

    has_proof = confidence > 0

    if value == wanted:
        return ConditionState.MET if has_proof else ConditionState.UNPROVEN
    return ConditionState.NOT_MET if has_proof else ConditionState.UNKNOWN


def check_condition(facts: ExtractedFacts, name: str, wanted: str) -> ConditionState:
    """Check one condition, for a single fact or for the list of domains."""
    fact = getattr(facts, name)
    entries = fact if isinstance(fact, list) else [fact]
    states = [check_value(entry.value, entry.confidence, wanted) for entry in entries]

    # A list can give several states. The wanted value counts first, wherever it is in the list.
    for state in (ConditionState.MET, ConditionState.UNPROVEN, ConditionState.NOT_MET):
        if state in states:
            return state
    return ConditionState.UNKNOWN


def match_status(facts: ExtractedFacts, criterion: Criterion) -> MatchStatus | None:
    """Decide one criterion: triggered, possible, or None if it does not match."""
    states = {name: check_condition(facts, name, wanted) for name, wanted in criterion.when.items()}

    if ConditionState.NOT_MET in states.values():
        return None
    if states[criterion.main] == ConditionState.UNKNOWN:
        return None
    if all(state == ConditionState.MET for state in states.values()):
        return MatchStatus.TRIGGERED
    return MatchStatus.POSSIBLE


def match_criteria(facts: ExtractedFacts, criteria: list[Criterion]) -> list[CriterionMatch]:
    """Compare every criterion with the facts and return the matches in the order of `criteria`.

    Each condition has one of four states:
    - met: the fact has this value and a confidence above 0.
    - unproven: the fact has this value, but confidence 0.
    - unknown: the value is "unknown", or it is a different value with confidence 0.
    - not met: the fact has a different value and a confidence above 0.

    For the list field `domains`, "has this value" means that the list contains it. There is
    no other confidence threshold.

    The result of one criterion, first match wins:
    1. any condition not met: no match.
    2. the main condition unknown: no match.
    3. all conditions met: "triggered".
    4. otherwise: "possible".

    A "possible" match returns the same `check_chunks` as a "triggered" one.
    """
    matches = []
    for criterion in criteria:
        status = match_status(facts, criterion)
        if status is not None:
            matches.append(
                CriterionMatch(
                    criterion_id=criterion.id,
                    status=status,
                    search_phrase=criterion.search_phrase,
                    check_chunks=criterion.check_chunks,
                )
            )
    return matches
