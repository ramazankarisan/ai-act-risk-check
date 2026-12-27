"""Rules node: decides which provisions to check, from the extracted facts alone, without an LLM.

The criteria are data (`data/rules/criteria_map.yaml`); this module only matches them.
"""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ai_act_check.facts import ExtractedFacts


class Criterion(BaseModel):
    """One row of the criteria map: which chunks to check if all conditions match."""

    model_config = ConfigDict(extra="forbid")  # a misspelled field name is an error

    id: str
    when: dict[str, str] = Field(min_length=1)  # field of ExtractedFacts -> value
    check_chunks: list[str] = Field(min_length=1)  # corpus chunk ids
    source: str = Field(min_length=1)
    review_status: Literal["draft", "accepted", "changed"]


class MatchStatus(StrEnum):
    """How sure a match is."""

    TRIGGERED = "triggered"  # every condition is proven
    POSSIBLE = "possible"  # at least one condition matches, none is ruled out


class CriterionMatch(BaseModel):
    """A criterion that matches the facts, with the chunks to check."""

    criterion_id: str
    status: MatchStatus
    check_chunks: list[str]


def match_criteria(facts: ExtractedFacts, criteria: list[Criterion]) -> list[CriterionMatch]:
    """Compare every criterion with the facts and return the matches in the order of `criteria`.

    Each condition has one of four states:
    - met: the fact has this value and a confidence above 0.
    - unproven: the fact has this value, but confidence 0.
    - unknown: the value is "unknown", or it is a different value with confidence 0.
    - not met: the fact has a different value and a confidence above 0.

    For the list field `domains`, "has this value" means that the list contains it. There is
    no other confidence threshold.

    The states of all conditions of one criterion give the result:
    - all met: "triggered".
    - at least one met or unproven, the rest unknown: "possible".
    - any not met: no match.
    - all unknown: no match.

    A "possible" match returns the same `check_chunks` as a "triggered" one.
    """
    raise NotImplementedError  # TODO(ramazan)
