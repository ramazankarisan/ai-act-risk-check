"""Facts extracted from a use-case description, and the check that their evidence is real."""

import logging
import re
from enum import StrEnum

from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

UNKNOWN = "unknown"
MAX_QUOTE_WORDS = 12

# Used in the JSON schema and in the extractor prompt, so the two cannot drift apart.
GENERATES_CONTENT_DEFINITION = (
    "True if the system creates new text, images, audio or video, including the replies of a "
    "generative chatbot. False only if the description says outputs are prewritten or selected "
    "from fixed texts. Unknown if the description does not say how outputs are made."
)

# Word and other editors replace straight quotes and apostrophes with curly ones, and can insert
# special hyphens. They are written as codes, because they are hard to tell apart in an editor.
_PLAIN_CHARACTERS = str.maketrans(
    {
        **dict.fromkeys("\u2018\u2019\u201a\u201b", "'"),  # single quotes and apostrophe
        **dict.fromkeys("\u201c\u201d\u201e\u201f", '"'),  # double quotes
        **dict.fromkeys("\u2010\u2011", "-"),  # hyphen and non-breaking hyphen
    }
)

# A quote must not start or end inside a word or number of the text. `(?<!x)` means "not
# preceded by x" and `(?!x)` means "not followed by x".
_NOT_INSIDE_BEFORE = r"(?<!\w)(?<!\d[.,])(?<!(?<!\w)-)"  # "smart", "1.5", "-5" but not "2023-2024"
_NOT_INSIDE_AFTER = r"(?!\w)(?![.,]\d)"  # "chatbot", "1.5"

# A quote must not leave out a negation that is joined to its first or last word.
_NOT_NEGATED_BEFORE = r"(?<!\bnon-)"  # "biometric data" is not a quote from "non-biometric data"
_NOT_NEGATED_AFTER = r"(?!'t\b)"  # "users can" is not a quote from "users can't"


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
    domains: list[Fact[Domain]] = Field(min_length=1)  # one entry with its own quote per area
    uses_biometrics: Fact[Answer]
    infers_emotions: Fact[Answer]
    in_workplace_or_education: Fact[Answer]
    scores_social_behaviour: Fact[Answer]
    influences_decisions: Fact[Answer]
    targets_vulnerable_groups: Fact[Answer]
    interacts_with_people: Fact[Answer]
    generates_content: Fact[Answer] = Field(description=GENERATES_CONTENT_DEFINITION)


def quote_in_text(quote: str, text: str) -> bool:
    """True if the quote appears word for word in the text.

    Case, extra spaces, curly versus straight quotes and special hyphens are ignored.

    Only whole words and numbers match: "art" is not a quote from "smart", and "5 million" is
    not one from "1.5 million". Quotes that are too short to prove anything never match.

    A quote that cuts off "n't" or "non-" ("can" from "can't", "biometric" from
    "non-biometric") does not match either. Other negations, such as a separate "not" next to
    the quote, are not noticed.
    """
    quote, text = _normalise(quote), _normalise(text)
    if not _is_long_enough(quote):
        return False
    before = _NOT_INSIDE_BEFORE + _NOT_NEGATED_BEFORE
    after = _NOT_INSIDE_AFTER + _NOT_NEGATED_AFTER
    return re.search(before + re.escape(quote) + after, text) is not None


def _is_long_enough(quote: str) -> bool:
    """True for at least two words, or one word of four or more letters ("the" is no proof)."""
    words = re.findall(r"[^\W_]+", quote)  # letters and digits only
    return len(words) >= 2 or any(len(word) >= 4 for word in words)


def check_evidence(facts: ExtractedFacts, description: str) -> ExtractedFacts:
    """Return a copy of the facts where every fact without real evidence has confidence 0.

    A known value must not be empty and needs a quote from the description. "unknown" needs
    none, but if it comes with a quote, that quote must be real too. Spellings such as
    "Unknown" become "unknown". Each entry of `domains` is checked on its own, then
    contradictions and duplicates are removed.
    """
    checked: dict[str, object] = {}
    for name in ExtractedFacts.model_fields:
        if name != "domains":
            checked[name] = _check_fact(name, getattr(facts, name), description)
    domains = [_check_fact("domains", fact, description) for fact in facts.domains]
    return facts.model_copy(update={**checked, "domains": _clean_domains(domains)})


def _clean_domains(domains: list[Fact[Domain]]) -> list[Fact[Domain]]:
    """Return one entry per area, the most confident one, without contradictions.

    `other` and `unknown` mean "no Annex III area", so they are dropped if an area is listed,
    even one with confidence 0: a possible area must stay visible. `other` beats `unknown`.
    """
    best: dict[Domain, Fact[Domain]] = {}
    for fact in domains:
        if fact.value not in best or fact.confidence > best[fact.value].confidence:
            best[fact.value] = fact
    for fallback in (Domain.UNKNOWN, Domain.OTHER):
        if len(best) > 1:
            best.pop(fallback, None)
    return list(best.values())


def _check_fact[T: str](name: str, fact: Fact[T], description: str) -> Fact[T]:
    """Check one fact and log a warning if its quote is longer than `MAX_QUOTE_WORDS`."""
    n_words = len(fact.evidence.split())
    if n_words > MAX_QUOTE_WORDS:
        # Only the length: a description may contain details that do not belong in a log.
        logger.warning("%s: quote has %d words, max is %d", name, n_words, MAX_QUOTE_WORDS)
    if _normalise(fact.value) == UNKNOWN:
        fact = fact.model_copy(update={"value": type(fact.value)(UNKNOWN)})
    return fact if _is_supported(fact, description) else _without_confidence(fact)


def _is_supported[T: str](fact: Fact[T], description: str) -> bool:
    """True if the fact has a value and a real quote, or is "unknown" without a quote."""
    if fact.value == UNKNOWN and not fact.evidence.strip():
        return True
    return bool(fact.value.strip()) and quote_in_text(fact.evidence, description)


def _without_confidence[T: str](fact: Fact[T]) -> Fact[T]:
    """Return a copy of the fact with confidence 0; value and quote stay visible."""
    return fact.model_copy(update={"confidence": 0.0})


def _normalise(text: str) -> str:
    """Return the text for comparison: lower case, single spaces, plain quotes and hyphens."""
    return " ".join(text.translate(_PLAIN_CHARACTERS).casefold().split())
