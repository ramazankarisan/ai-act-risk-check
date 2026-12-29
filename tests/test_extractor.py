"""Tests for the extracted facts, the evidence check and the LLM extractor (fake LLM)."""

import copy
import json
import logging
from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

from ai_act_check.extractor import SYSTEM_PROMPT, LLMExtractor
from ai_act_check.facts import (
    GENERATES_CONTENT_DEFINITION,
    Answer,
    Domain,
    ExtractedFacts,
    quote_in_text,
)
from ai_act_check.ports import Extractor, Usage

DESCRIPTION = """\
Mailfold Clinics puts a chatbot on its website. Patients ask it about opening hours, and
reception staff read the chat logs."""


def fact(value: str, evidence: str = "", confidence: float = 0.9) -> dict[str, Any]:
    """Build one field of the LLM's JSON answer."""
    return {"value": value, "confidence": confidence, "evidence": evidence}


# A correct answer for DESCRIPTION, as the raw JSON an LLM would return.
GOOD_ANSWER: dict[str, Any] = {
    "purpose": fact("answer patients' questions", "Patients ask it about opening hours"),
    "users": fact("reception staff", "reception staff read the chat logs"),
    "affected_persons": fact("patients", "Patients"),
    "data_types": fact("chat logs", "chat logs"),
    "domains": [fact("essential_services", "Mailfold Clinics")],
    "uses_biometrics": fact("unknown"),
    "infers_emotions": fact("unknown"),
    "in_workplace_or_education": fact("unknown"),
    "scores_social_behaviour": fact("unknown"),
    "influences_decisions": fact("unknown"),
    "targets_vulnerable_groups": fact("unknown"),
    "interacts_with_people": fact("true", "puts a chatbot on its website"),
    "generates_content": fact("unknown", confidence=0.4),
}


def answer_with(**changes: object) -> dict[str, Any]:
    """Return a copy of the correct answer with some fields replaced."""
    return {**copy.deepcopy(GOOD_ANSWER), **changes}


class FakeLLM:
    """Returns fixed JSON, validated against the schema like the real client does."""

    def __init__(self, answer: object) -> None:
        self.raw = json.dumps(answer)
        self.system = ""
        self.user = ""

    def complete_json[T: BaseModel](
        self, system: str, user: str, schema: type[T]
    ) -> tuple[T, Usage]:
        self.system, self.user = system, user
        usage = Usage(model="gpt-test", input_tokens=1, output_tokens=1, latency_ms=1.0)
        return schema.model_validate_json(self.raw), usage


def extract(answer: object) -> ExtractedFacts:
    """Run the extractor on DESCRIPTION with a fixed LLM answer."""
    extractor: Extractor = LLMExtractor(FakeLLM(answer))  # mypy checks the Protocol here
    return extractor.extract(DESCRIPTION)


def confidences(facts: ExtractedFacts) -> dict[str, float]:
    """Return the confidence of every field except the list `domains`."""
    names = [name for name in ExtractedFacts.model_fields if name != "domains"]
    return {name: getattr(facts, name).confidence for name in names}


def test_normal_case_keeps_values_and_confidence() -> None:
    facts = extract(GOOD_ANSWER)

    assert facts.model_dump(mode="json") == GOOD_ANSWER
    assert facts.domains[0].value is Domain.ESSENTIAL_SERVICES
    assert facts.interacts_with_people.value is Answer.TRUE


def test_extractor_sends_rules_and_description() -> None:
    llm = FakeLLM(GOOD_ANSWER)

    LLMExtractor(llm).extract(DESCRIPTION)

    assert llm.system == SYSTEM_PROMPT
    assert DESCRIPTION in llm.user


def test_invented_quote_sets_only_that_confidence_to_zero() -> None:
    facts = extract(answer_with(users=fact("doctors", "doctors read the chat logs")))

    before = confidences(ExtractedFacts.model_validate(GOOD_ANSWER))
    assert confidences(facts) == {**before, "users": 0.0}
    assert facts.users.value == "doctors"  # kept, so a reviewer can see what was claimed
    assert facts.users.evidence == "doctors read the chat logs"


@pytest.mark.parametrize("evidence", ["", "   "])
def test_known_value_without_quote_gets_zero_confidence(evidence: str) -> None:
    facts = extract(answer_with(uses_biometrics=fact("false", evidence)))

    assert facts.uses_biometrics.confidence == 0


def test_unknown_needs_no_quote() -> None:
    facts = extract(answer_with(purpose=fact("unknown"), domains=[fact("unknown")]))

    assert facts.purpose.confidence == 0.9
    assert facts.domains[0].confidence == 0.9
    assert facts.infers_emotions.value is Answer.UNKNOWN
    assert facts.infers_emotions.confidence == 0.9


def test_other_spellings_of_unknown_are_normalised() -> None:
    facts = extract(answer_with(users=fact(" Unknown ")))

    assert facts.users.value == "unknown"
    assert facts.users.confidence == 0.9
    assert facts.uses_biometrics.value is Answer.UNKNOWN  # enum values stay enum values


def test_unknown_with_a_real_quote_keeps_its_confidence() -> None:
    facts = extract(answer_with(infers_emotions=fact("unknown", "chat logs")))

    assert facts.infers_emotions.confidence == 0.9


def test_empty_value_gets_zero_confidence_even_with_a_real_quote() -> None:
    facts = extract(answer_with(users=fact(" ", "reception staff")))

    assert facts.users.confidence == 0


def test_unknown_with_an_invented_quote_gets_zero_confidence() -> None:
    facts = extract(answer_with(infers_emotions=fact("unknown", "it reads their mood")))

    assert facts.infers_emotions.confidence == 0


def test_a_system_can_have_several_domains_each_with_its_own_check() -> None:
    domains = [
        fact("essential_services", "Mailfold Clinics"),
        fact("employment", "staff are evaluated by the chatbot"),  # invented
    ]

    facts = extract(answer_with(domains=domains))

    assert [entry.value for entry in facts.domains] == [
        Domain.ESSENTIAL_SERVICES,
        Domain.EMPLOYMENT,
    ]
    assert [entry.confidence for entry in facts.domains] == [0.9, 0.0]


@pytest.mark.parametrize(
    ("listed", "kept"),
    [
        (["unknown", "employment"], ["employment"]),
        (["employment", "other"], ["employment"]),
        (["unknown", "other"], ["other"]),
        (["unknown", "other", "education", "employment"], ["education", "employment"]),
        (["unknown", "unknown"], ["unknown"]),
    ],
)
def test_contradictory_domains_are_cleaned(listed: list[str], kept: list[str]) -> None:
    domains = [fact(d, "" if d == "unknown" else "Mailfold Clinics") for d in listed]

    facts = extract(answer_with(domains=domains))

    assert [entry.value for entry in facts.domains] == kept


@pytest.mark.parametrize("invented_first", [True, False])
def test_duplicate_domain_keeps_the_entry_with_real_evidence(invented_first: bool) -> None:
    real, invented = fact("employment", "Mailfold Clinics"), fact("employment", "not in the text")
    domains = [invented, real] if invented_first else [real, invented]

    facts = extract(answer_with(domains=domains))

    assert [(d.evidence, d.confidence) for d in facts.domains] == [("Mailfold Clinics", 0.9)]


def test_area_with_invented_quote_is_not_hidden_by_other() -> None:
    domains = [fact("employment", "not in the text"), fact("other", "Mailfold Clinics")]

    facts = extract(answer_with(domains=domains))

    assert [(d.value, d.confidence) for d in facts.domains] == [(Domain.EMPLOYMENT, 0.0)]


@pytest.mark.parametrize(
    "name", ["scores_social_behaviour", "influences_decisions", "targets_vulnerable_groups"]
)
def test_facts_for_prohibited_practices_are_extracted_and_checked(name: str) -> None:
    real = extract(answer_with(**{name: fact("true", "Patients ask it")}))
    invented = extract(answer_with(**{name: fact("true", "not in the text")}))

    assert getattr(real, name).value is Answer.TRUE
    assert getattr(real, name).confidence == 0.9
    assert getattr(invented, name).confidence == 0


def test_the_prompt_explains_every_field() -> None:
    for name in ExtractedFacts.model_fields:
        assert f"- {name}: " in SYSTEM_PROMPT


def test_in_workplace_or_education_is_checked_like_the_other_answers() -> None:
    facts = extract(answer_with(in_workplace_or_education=fact("true", "reception staff")))
    invented = extract(answer_with(in_workplace_or_education=fact("true", "at school")))

    assert facts.in_workplace_or_education.value is Answer.TRUE
    assert facts.in_workplace_or_education.confidence == 0.9
    assert invented.in_workplace_or_education.confidence == 0


@pytest.mark.parametrize(
    ("description", "value", "evidence"),
    [
        ("A chatbot writes a new reply to every question.", "true", "writes a new reply"),
        ("A chatbot picks its replies from fixed texts.", "false", "replies from fixed texts"),
        ("A chatbot answers questions about parking.", "unknown", ""),
    ],
    ids=["true-creates-new-text", "false-fixed-texts", "unknown-not-stated"],
)
def test_generates_content_keeps_each_answer(description: str, value: str, evidence: str) -> None:
    llm = FakeLLM(answer_with(generates_content=fact(value, evidence)))

    facts = LLMExtractor(llm).extract(description)

    assert facts.generates_content.value is Answer(value)
    assert facts.generates_content.confidence == 0.9


def test_generates_content_definition_is_in_the_prompt_and_the_schema() -> None:
    schema = ExtractedFacts.model_json_schema()

    assert GENERATES_CONTENT_DEFINITION in SYSTEM_PROMPT
    assert schema["properties"]["generates_content"]["description"] == GENERATES_CONTENT_DEFINITION


TWELVE_WORDS = "Mailfold Clinics puts a chatbot on its website. Patients ask it about"
THIRTEEN_WORDS = f"{TWELVE_WORDS} opening"


def test_long_quote_logs_a_warning_but_keeps_its_confidence(
    caplog: pytest.LogCaptureFixture,
) -> None:
    long_domain = fact("essential_services", THIRTEEN_WORDS)
    with caplog.at_level(logging.WARNING):
        facts = extract(answer_with(purpose=fact("answers", THIRTEEN_WORDS), domains=[long_domain]))

    assert [record.getMessage() for record in caplog.records] == [
        "purpose: quote has 13 words, max is 12",
        "domains: quote has 13 words, max is 12",
    ]
    assert facts.purpose.confidence == 0.9


def test_quote_of_twelve_words_logs_nothing(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING):
        extract(answer_with(purpose=fact("answers", TWELVE_WORDS)))

    assert caplog.records == []


def missing_field() -> dict[str, Any]:
    """The correct answer without its last field."""
    return {name: value for name, value in GOOD_ANSWER.items() if name != "generates_content"}


@pytest.mark.parametrize(
    "answer",
    [
        missing_field(),
        answer_with(domains=[fact("healthcare", "Mailfold Clinics")]),
        answer_with(domains=[]),
        answer_with(domains=fact("other", "Mailfold Clinics")),
        answer_with(uses_biometrics=fact("maybe")),
        answer_with(purpose=fact("unknown", confidence=1.5)),
        answer_with(purpose=fact("unknown", confidence=-0.1)),
        "not an object",
    ],
    ids=[
        "missing-field",
        "bad-domain",
        "no-domain",
        "domain-not-a-list",
        "bad-answer",
        "too-high",
        "negative",
        "no-object",
    ],
)
def test_invalid_output_raises(answer: object) -> None:
    with pytest.raises(ValidationError):
        extract(answer)


@pytest.mark.parametrize(
    ("quote", "expected"),
    [
        ("puts a chatbot on its website", True),
        ("PUTS A  Chatbot", True),
        ("opening hours, and reception staff", True),  # spans a line break
        ("read the chat logs.", True),
        ("a chatbot on the website", False),  # one word changed
        ("puts a chatbot ... opening hours", False),  # joined parts
        ("staff reception", False),
        ("chat", True),
        ("bot", False),  # only part of "chatbot"
        ("open", False),
        ("", False),
        (".", False),
        ("a", False),  # in the text, but proves nothing
        ("its", False),
        ("on its", True),
    ],
)
def test_quote_in_text(quote: str, expected: bool) -> None:
    assert quote_in_text(quote, DESCRIPTION) is expected


@pytest.mark.parametrize(
    ("quote", "text", "expected"),
    [
        ("5 million users", "It has 1.5 million users", False),
        ("1.5 million users", "It has 1.5 million users", True),
        ("costs 1", "It costs 1.5 euros", False),
        ("costs 1", "It costs 1, not 2", True),
        ("5 million users", "It has 1,5 million users", False),
        ("costs 1", "It costs 1,5 euros", False),
        ("5% growth", "It shows -5% growth", False),
        ("5 percent", "-5 percent this year", False),
        ("5 percent", "Growth (-5 percent) this year", False),
        ("sorts people", "it resorts people", False),
        ("sort people", "they sort peoples", False),
        ("2024 pilot", "The 2023-2024 pilot", True),
        ("_ _", "A form _ _ field", False),
        ("- -", "One - - two", False),
    ],
)
def test_quote_in_text_does_not_cut_numbers(quote: str, text: str, expected: bool) -> None:
    assert quote_in_text(quote, text) is expected


# As pasted from Word: curly quotes, a curly apostrophe and a non-breaking space.
WORD_TEXT = "The tool reads patients\u2019 files and flags \u201curgent\u201d cases for\u00a0staff."


@pytest.mark.parametrize(
    "quote",
    [
        "reads patients' files",
        "reads patients\u2019 files",
        'flags "urgent" cases for staff',
        "flags \u201eurgent\u201c cases",  # German style quotes
    ],
)
def test_quote_from_word_text_is_found_and_stored_unchanged(quote: str) -> None:
    llm = FakeLLM(answer_with(purpose=fact("triage", quote)))

    facts = LLMExtractor(llm).extract(WORD_TEXT)

    assert facts.purpose.confidence == 0.9
    assert facts.purpose.evidence == quote


def test_curly_quote_is_found_in_straight_text() -> None:
    assert quote_in_text("the patient\u2019s \u2018file\u2019", "Reads the patient's 'file' first")


@pytest.mark.parametrize(
    ("curly", "straight"),
    [(char, "'") for char in "\u2018\u2019\u201a\u201b"]
    + [(char, '"') for char in "\u201c\u201d\u201e\u201f"],
)
def test_every_curly_character_equals_its_straight_one(curly: str, straight: str) -> None:
    assert quote_in_text(f"flags {straight}urgent cases", f"It flags {curly}urgent cases first")


def test_single_and_double_quotes_stay_different() -> None:
    assert not quote_in_text("flags 'urgent' cases", WORD_TEXT)


@pytest.mark.parametrize(
    ("quote", "text", "expected"),
    [
        ("users can", "Our users can't log in.", False),
        ("users can", "Our users can\u2019t log in.", False),  # curly apostrophe
        ("biometric data", "It uses non-biometric data.", False),
        ("Biometric data", "Non-biometric data only.", False),
        ("biometric data", "It uses non\u2011biometric data.", False),  # non-breaking hyphen
        ("biometric data", "It uses non\u2010biometric data.", False),
        ("non-biometric data", "It uses non\u2011biometric data.", True),
        ("users can", "Can users log in? Our users can't.", False),  # before a full stop
        ("users can", "Our users can't", False),  # at the end of the text
        ("users can't log in", "Our users can't log in.", True),
        ("non-biometric data", "It uses non-biometric data.", True),
        ("users can", "Users can't pay, but users can log in.", True),  # found further on
        ("reads the patient", "It reads the patient's file.", True),  # possessive, no negation
        ("term contracts", "It checks long-term contracts.", True),  # other hyphens are fine
    ],
)
def test_quote_must_not_cut_off_a_joined_negation(quote: str, text: str, expected: bool) -> None:
    assert quote_in_text(quote, text) is expected


def test_quote_from_the_prompt_is_not_evidence() -> None:
    # The user message starts with "Description:", but the use case does not say that.
    facts = extract(answer_with(users=fact("someone", "Description: Mailfold Clinics")))

    assert facts.users.confidence == 0


def test_quote_with_regex_characters_is_matched_literally() -> None:
    assert quote_in_text("costs $5 (net)", "It costs $5 (net) per month")
    assert not quote_in_text("c.sts", "It costs $5")
