"""Tests for the extracted facts, the evidence check and the LLM extractor (fake LLM)."""

import copy
import json
from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

from ai_act_check.extractor import SYSTEM_PROMPT, LLMExtractor
from ai_act_check.facts import Answer, Domain, ExtractedFacts, quote_in_text
from ai_act_check.ports import Extractor, Usage

DESCRIPTION = """\
Mailfold Clinics puts a chatbot on its website. Patients ask it about opening hours, and
reception staff read the chat logs."""


def fact(value: str, evidence: str = "", confidence: float = 0.9) -> dict[str, Any]:
    """Build one field of the LLM's JSON answer."""
    return {"value": value, "confidence": confidence, "evidence": evidence}


# A correct answer for DESCRIPTION, as the raw JSON an LLM would return.
GOOD_ANSWER: dict[str, dict[str, Any]] = {
    "purpose": fact("answer patients' questions", "Patients ask it about opening hours"),
    "users": fact("reception staff", "reception staff read the chat logs"),
    "affected_persons": fact("patients", "Patients"),
    "data_types": fact("chat logs", "chat logs"),
    "domain": fact("other", "Mailfold Clinics"),
    "uses_biometrics": fact("unknown"),
    "infers_emotions": fact("unknown"),
    "interacts_with_people": fact("true", "puts a chatbot on its website"),
    "generates_content": fact("unknown", confidence=0.4),
}


def answer_with(**changes: dict[str, Any]) -> dict[str, dict[str, Any]]:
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
    """Return the confidence of every field."""
    return {name: getattr(facts, name).confidence for name in ExtractedFacts.model_fields}


def test_normal_case_keeps_values_and_confidence() -> None:
    facts = extract(GOOD_ANSWER)

    assert facts.model_dump(mode="json") == GOOD_ANSWER
    assert facts.domain.value is Domain.OTHER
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
    facts = extract(answer_with(purpose=fact("unknown"), domain=fact("unknown")))

    assert facts.purpose.confidence == 0.9
    assert facts.domain.confidence == 0.9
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


def missing_field() -> dict[str, dict[str, Any]]:
    """The correct answer without its last field."""
    return {name: value for name, value in GOOD_ANSWER.items() if name != "generates_content"}


@pytest.mark.parametrize(
    "answer",
    [
        missing_field(),
        answer_with(domain=fact("healthcare", "Mailfold Clinics")),
        answer_with(uses_biometrics=fact("maybe")),
        answer_with(purpose=fact("unknown", confidence=1.5)),
        answer_with(purpose=fact("unknown", confidence=-0.1)),
        "not an object",
    ],
    ids=["missing-field", "bad-domain", "bad-answer", "too-high", "negative", "no-object"],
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
    ],
)
def test_quote_in_text(quote: str, expected: bool) -> None:
    assert quote_in_text(quote, DESCRIPTION) is expected


def test_quote_with_regex_characters_is_matched_literally() -> None:
    assert quote_in_text("costs $5 (net)", "It costs $5 (net) per month")
    assert not quote_in_text("c.sts", "It costs $5")
