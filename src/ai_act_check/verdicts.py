"""Verdicts of the judge, and the final decision that combines them."""

from collections.abc import Sequence
from enum import StrEnum

from pydantic import BaseModel

from ai_act_check.risk import RiskClass

OTHER = "other"  # id of the group for everything that no matched rule covers


class VerdictClass(StrEnum):
    """What one group of provisions means for the system."""

    PROHIBITED = "prohibited"
    HIGH_RISK = "high_risk"
    TRANSPARENCY = "transparency"
    NONE = "none"  # the provisions do not apply
    UNCLEAR = "unclear"  # the description does not say enough


class PossibleClass(StrEnum):
    """What an unclear verdict could still be."""

    PROHIBITED = "prohibited"
    HIGH_RISK = "high_risk"
    TRANSPARENCY = "transparency"


class Verdict(BaseModel):
    """The judge's answer for one group: a matched rule, or `other`."""

    criterion_id: str
    risk_class: VerdictClass
    could_be: PossibleClass | None  # the most severe class possible; only if unclear
    citations: list[str]  # chunk ids
    reason: str


class Decision(BaseModel):
    """The final risk class of a case."""

    risk_class: RiskClass
    needs_review: bool
    caused_by: list[str]  # if unclear: criterion ids of the verdicts that caused it


# From least to most severe. "none" and "unclear" are not on this ladder.
SEVERITY = {"minimal": 0, "transparency": 1, "high_risk": 2, "prohibited": 3}


def combine_verdicts(verdicts: Sequence[Verdict]) -> Decision:
    """Combine all verdicts of one case into the final decision.

    From most to least severe: prohibited > high_risk > transparency > minimal.

    1. The final class is the most severe class of all verdicts. "none" and "unclear" are not
       classes here.
    2. If no verdict has a class, the final class is minimal.
    3. If an unclear verdict could be more severe than that class (see `could_be`), the final
       class is unclear and `needs_review` is true. Otherwise `needs_review` is false.

    `caused_by` lists the criterion ids of the unclear verdicts from rule 3, in the order of
    `verdicts`. It is empty if the final class is not unclear.

    `verify_verdicts` makes sure that `could_be` is set for every unclear verdict.
    """
    highest = "minimal"
    for verdict in verdicts:
        if verdict.risk_class in SEVERITY and SEVERITY[verdict.risk_class] > SEVERITY[highest]:
            highest = verdict.risk_class

    caused_by = [
        verdict.criterion_id
        for verdict in verdicts
        if verdict.risk_class is VerdictClass.UNCLEAR
        and verdict.could_be is not None
        and SEVERITY[verdict.could_be] > SEVERITY[highest]
    ]
    if caused_by:
        return Decision(risk_class=RiskClass.UNCLEAR, needs_review=True, caused_by=caused_by)
    return Decision(risk_class=RiskClass(highest), needs_review=False, caused_by=[])
