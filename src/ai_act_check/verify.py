"""Verify: check the judge's verdicts in code, without an LLM."""

from collections.abc import Sequence

from pydantic import BaseModel

from ai_act_check.judge import JudgeGroup, provisions
from ai_act_check.verdicts import PossibleClass, Verdict, VerdictClass

# What an unclear verdict counts as if the judge does not say what it could be. The most severe
# class is the safe side: a human looks at the case.
WORST_CASE = PossibleClass.PROHIBITED


class Verification(BaseModel):
    """The checked verdicts, and what was wrong with the judge's answer."""

    verdicts: list[Verdict]  # in the order of the groups
    removed_citations: dict[str, list[str]]  # criterion id -> ids that were not in the prompt
    missing_verdicts: list[str]  # groups without a verdict
    missing_could_be: list[str]  # groups with an unclear verdict that does not say could_be
    double_verdicts: list[str]  # groups with more than one verdict; all of them are kept
    unknown_groups: list[str]  # ids in the answer that are not a group; their verdicts are dropped


def verify_verdicts(verdicts: Sequence[Verdict], groups: Sequence[JudgeGroup]) -> Verification:
    """Keep only citations that were in the prompt, and make every verdict usable.

    - A verdict without a citation left becomes unclear and keeps its class as `could_be`.
      "none" stays: that a provision does not apply needs no citation.
    - An unclear verdict without `could_be`, and a group without a verdict, count as
      `WORST_CASE`.
    - If a group has several verdicts, all are kept.
    """
    known_chunks = provisions(groups)
    group_ids = [group.criterion_id for group in groups]
    checked: list[Verdict] = []
    removed: dict[str, list[str]] = {}
    missing: list[str] = []
    no_could_be: list[str] = []

    for group_id in group_ids:
        answers = [verdict for verdict in verdicts if verdict.criterion_id == group_id]
        if not answers:
            missing.append(group_id)
            checked.append(_missing_verdict(group_id))
        for verdict in answers:
            invented = [i for i in verdict.citations if i not in known_chunks]
            if invented:
                removed.setdefault(group_id, []).extend(invented)
            if verdict.risk_class == VerdictClass.UNCLEAR and verdict.could_be is None:
                no_could_be.append(group_id)
            checked.append(_checked(verdict, [i for i in verdict.citations if i in known_chunks]))

    return Verification(
        verdicts=checked,
        removed_citations=removed,
        missing_verdicts=missing,
        missing_could_be=no_could_be,
        double_verdicts=[i for i in group_ids if [v.criterion_id for v in verdicts].count(i) > 1],
        unknown_groups=[v.criterion_id for v in verdicts if v.criterion_id not in group_ids],
    )


def _checked(verdict: Verdict, citations: list[str]) -> Verdict:
    """Return the verdict with its valid citations and a matching class and `could_be`."""
    risk_class = verdict.risk_class
    could_be: PossibleClass | None = None  # only an unclear verdict has it
    if risk_class is VerdictClass.UNCLEAR:
        could_be = verdict.could_be or WORST_CASE
    elif risk_class is not VerdictClass.NONE and not citations:
        could_be = PossibleClass(risk_class.value)
        risk_class = VerdictClass.UNCLEAR
    return verdict.model_copy(
        update={"risk_class": risk_class, "could_be": could_be, "citations": citations}
    )


def _missing_verdict(criterion_id: str) -> Verdict:
    """Stand in for a verdict that the judge did not give."""
    return Verdict(
        criterion_id=criterion_id,
        risk_class=VerdictClass.UNCLEAR,
        could_be=WORST_CASE,
        citations=[],
        reason="The judge gave no verdict for this group.",
    )
