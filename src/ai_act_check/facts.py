"""Facts extracted from a use-case description, and the check that their evidence is real."""

import re
from enum import StrEnum

from pydantic import BaseModel, Field

UNKNOWN = "unknown"


class Domain(StrEnum):
    """The eight areas of Annex III, plus `other` (none of them) and `unknown` (not stated)."""

    BIOMETRICS = "biometrics"
    CRITICAL_INFRASTRUCTURE = "critical_infrastructure"
    EDUCATION = "education"
    EMPLOYMENT = "employment"
    ESSENTIAL_SERVICES = "essential_services"
    LAW_ENFORCEMENT = "law_enforcement"
    MIGRATION = "migration"
    JUSTICE_AND_DEMOCRACY = "justice_and_democracy"
    OTHER = "other"
    UNKNOWN = UNKNOWN


class Answer(StrEnum):
    """A yes/no answer that may also be missing from the description."""

    TRUE = "true"
    FALSE = "false"
    UNKNOWN = UNKNOWN


class Fact[T: str](BaseModel):
    """One extracted value with its confidence and the quote that supports it.

    `T` is the type of the value: free text, a `Domain` or an `Answer`.
    """

    value: T
    confidence: float = Field(ge=0, le=1)
    evidence: str  # short quote from the description; empty if the value is "unknown"


class ExtractedFacts(BaseModel):
    """What a use-case description says about the AI system. Not stated means "unknown"."""

    purpose: Fact[str]
    users: Fact[str]
    affected_persons: Fact[str]
    data_types: Fact[str]
    domain: Fact[Domain]
    uses_biometrics: Fact[Answer]
    infers_emotions: Fact[Answer]
    interacts_with_people: Fact[Answer]
    generates_content: Fact[Answer]


def quote_in_text(quote: str, text: str) -> bool:
    """True if the quote appears word for word in the text, ignoring case and extra spaces.

    Only whole words match: "art" is not a quote from "smart". A quote needs at least one
    letter or digit.
    """
    quote, text = _normalise(quote), _normalise(text)
    if not re.search(r"\w", quote):
        return False
    # (?<!\w) and (?!\w): no letter or digit directly before or after the quote.
    return re.search(rf"(?<!\w){re.escape(quote)}(?!\w)", text) is not None


def check_evidence(facts: ExtractedFacts, description: str) -> ExtractedFacts:
    """Return a copy of the facts where every field without real evidence has confidence 0.

    A known value must not be empty and needs a quote from the description. "unknown" needs
    none, but if it comes with a quote, that quote must be real too. Spellings such as
    "Unknown" become "unknown".
    """
    checked: dict[str, Fact[str]] = {}
    for name in ExtractedFacts.model_fields:
        fact: Fact[str] = getattr(facts, name)
        if _normalise(fact.value) == UNKNOWN:
            fact = fact.model_copy(update={"value": type(fact.value)(UNKNOWN)})
        checked[name] = fact if _is_supported(fact, description) else _without_confidence(fact)
    return facts.model_copy(update=checked)


def _is_supported(fact: Fact[str], description: str) -> bool:
    """True if the fact has a value and a real quote, or is "unknown" without a quote."""
    if fact.value == UNKNOWN and not fact.evidence.strip():
        return True
    return bool(fact.value.strip()) and quote_in_text(fact.evidence, description)


def _without_confidence(fact: Fact[str]) -> Fact[str]:
    """Return a copy of the fact with confidence 0; value and quote stay visible."""
    return fact.model_copy(update={"confidence": 0.0})


def _normalise(text: str) -> str:
    """Lower-case the text and reduce every run of whitespace to one space."""
    return " ".join(text.casefold().split())
