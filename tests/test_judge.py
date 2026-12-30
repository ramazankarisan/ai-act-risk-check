"""Tests for the judge prompt and call, with a fake LLM."""

import hashlib

import pytest
from fakes import ScriptedLLM
from test_targeted_retrieval import make_chunk

from ai_act_check.judge import (
    SYSTEM_PROMPT,
    SYSTEM_PROMPTS,
    JudgeAnswer,
    JudgeGroup,
    build_groups,
    build_user_prompt,
    judge,
)
from ai_act_check.targeted_retrieval import ChunkOrigin, RetrievalResult, RetrievedChunk
from ai_act_check.verdicts import VerdictClass

RULE_GROUPS = {
    "emotions": [make_chunk("art-5-1-f"), make_chunk("shared")],
    "employment": [make_chunk("anx-III-4-a"), make_chunk("shared")],
}


def make_retrieval(**origins: str) -> RetrievalResult:
    """Build a retrieval with the two rule groups and one extra chunk per origin."""
    chunks = [
        RetrievedChunk(make_chunk(i), ChunkOrigin.RULE)
        for i in ["art-5-1-f", "shared", "anx-III-4-a"]
    ]
    chunks += [RetrievedChunk(make_chunk(i), ChunkOrigin(o)) for i, o in origins.items()]
    return RetrievalResult(chunks, RULE_GROUPS, [])


def group_ids(groups: list[JudgeGroup]) -> dict[str, list[str]]:
    return {g.criterion_id: [c.chunk_id for c in g.chunks] for g in groups}


def test_every_rule_is_a_group_and_other_has_the_rest() -> None:
    groups = build_groups(make_retrieval(default1="default", hit1="search"))

    assert group_ids(groups) == {
        "emotions": ["art-5-1-f", "shared"],
        "employment": ["anx-III-4-a", "shared"],
        "other": ["default1", "hit1"],
    }


def test_other_is_there_even_without_chunks() -> None:
    groups = build_groups(make_retrieval())

    assert group_ids(groups)["other"] == []
    assert "- other: -\n" in build_user_prompt("Text", groups)


def test_prompt_names_every_group_and_has_every_chunk_text_once() -> None:
    prompt = build_user_prompt("A tool for HR.", build_groups(make_retrieval(hit1="search")))

    assert "Use case:\nA tool for HR." in prompt
    assert "- emotions: art-5-1-f, shared\n" in prompt
    assert "- employment: anx-III-4-a, shared\n" in prompt
    assert "- other: hit1\n" in prompt
    for chunk_id in ["art-5-1-f", "shared", "anx-III-4-a", "hit1"]:
        assert prompt.count(f"text of {chunk_id}") == 1


def test_judge_makes_one_call_and_never_mentions_the_match_status() -> None:
    answer = JudgeAnswer(verdicts=[])
    llm = ScriptedLLM(answer)

    result, usage = judge("A tool for HR.", build_groups(make_retrieval()), llm)

    assert result == answer
    assert usage.model == "gpt-test"
    assert len(llm.calls) == 1
    system, user = llm.calls[0]
    assert system == SYSTEM_PROMPT
    assert "triggered" not in system + user


def test_system_prompt_names_both_ways_to_high_risk() -> None:
    text = " ".join(SYSTEM_PROMPT.split())

    assert "the conditions of Article 6(1)" in text
    assert "listed in Annex III and no exception in Article 6(3) applies" in text


def test_system_prompt_says_how_to_choose_and_what_other_means() -> None:
    text = " ".join(SYSTEM_PROMPT.split())

    assert "choose the most severe: prohibited, then high_risk, then transparency" in text
    assert "a class that no listed rule covers? If not, the verdict is none." in text


def test_system_prompt_explains_every_class() -> None:
    for risk_class in VerdictClass:
        assert f"- {risk_class}: " in SYSTEM_PROMPT


def test_system_prompt_says_when_an_exception_applies() -> None:
    prompt = " ".join(SYSTEM_PROMPT.split())

    assert "no stated fact and no claim points to an exception, it does not apply" in prompt
    assert "Stated facts prove the exception: it applies" in prompt
    assert "own claim supports the exception: the verdict is unclear and could_be is" in prompt


def test_system_prompt_accepts_conditions_from_a_normal_reading() -> None:
    prompt = " ".join(SYSTEM_PROMPT.split())

    assert "counts as fulfilled if it follows from a normal reading" in prompt
    assert (
        "- unclear: a fact that decides the class is missing, or the stated facts point" in prompt
    )


@pytest.mark.parametrize(
    ("version", "fingerprint"),
    [("v1", "35696ac8ad0a"), ("v1.1", "e111ae695697"), ("v1.2", "838483150fe4")],
)
def test_a_prompt_version_never_changes(version: str, fingerprint: str) -> None:
    """Evals name their prompt version. For another text, add a new version."""
    assert hashlib.sha256(SYSTEM_PROMPTS[version].encode()).hexdigest()[:12] == fingerprint


def test_judge_uses_the_chosen_prompt_version() -> None:
    llm = ScriptedLLM(JudgeAnswer(verdicts=[]))

    judge("A tool for HR.", build_groups(make_retrieval()), llm, prompt_version="v1")

    assert llm.calls[0][0] == SYSTEM_PROMPTS["v1"] != SYSTEM_PROMPT


def test_v1_2_is_v1_1_plus_one_rule() -> None:
    old, new = SYSTEM_PROMPTS["v1.1"].splitlines(), SYSTEM_PROMPTS["v1.2"].splitlines()
    rule = "- If stated facts speak both for and against an exception, the verdict is unclear."

    new.remove(rule)

    assert new == old
