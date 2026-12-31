"""Tests for the pipeline nodes and the whole graph, with fakes (no network)."""

from collections.abc import Sequence

import pytest
from fakes import ScriptedLLM
from langsmith import utils as langsmith_utils
from test_rules import make_criterion
from test_targeted_retrieval import FakeRetriever, make_chunk, make_facts

from ai_act_check import pipeline
from ai_act_check.facts import ExtractedFacts
from ai_act_check.judge import JudgeAnswer
from ai_act_check.pipeline import Nodes, PipelineState, build_pipeline, final_citations
from ai_act_check.risk import RiskClass
from ai_act_check.verdicts import Decision, PossibleClass, Verdict, VerdictClass

DESCRIPTION = "A tool reads the emotions of call center agents."
EMOTIONS = make_criterion(
    "emotions", "infers_emotions", "art-5-1-f", infers_emotions="true", uses_biometrics="true"
)
CHATBOT = make_criterion(
    "chatbot", "interacts_with_people", "art-50-1", interacts_with_people="true"
)
CHUNKS = {i: make_chunk(i) for i in ["art-5-1-f", "art-50-1", "art-95-1"]}

EMOTION_FACTS = make_facts(infers_emotions=("true", 0.9), uses_biometrics=("true", 0.9))
POSSIBLE_FACTS = make_facts(infers_emotions=("true", 0.9))  # biometrics unknown


class FakeExtractor:
    """Returns fixed facts and records the descriptions."""

    def __init__(self, facts: ExtractedFacts) -> None:
        self.facts = facts
        self.descriptions: list[str] = []

    def extract(self, description: str) -> ExtractedFacts:
        self.descriptions.append(description)
        return self.facts


def verdict(
    criterion_id: str,
    risk_class: str,
    *citations: str,
    could_be: PossibleClass | None = None,
) -> Verdict:
    return Verdict(
        criterion_id=criterion_id,
        risk_class=VerdictClass(risk_class),
        could_be=could_be,
        citations=list(citations),
        reason="Why.",
    )


def make_nodes(facts: ExtractedFacts, *verdicts: Verdict) -> Nodes:
    """Build the nodes with fakes; the judge answers with `verdicts`."""
    return Nodes(
        extractor=FakeExtractor(facts),
        retriever=FakeRetriever({"": ["hit-1"]}),
        llm=ScriptedLLM(JudgeAnswer(verdicts=list(verdicts))),
        criteria=[EMOTIONS, CHATBOT],
        chunks_by_id=CHUNKS,
    )


def run(facts: ExtractedFacts, *verdicts: Verdict) -> pipeline.PipelineResult:
    """Run the whole graph."""
    return pipeline.run_pipeline(DESCRIPTION, build_pipeline(make_nodes(facts, *verdicts)))


@pytest.fixture
def decide_prohibited(monkeypatch: pytest.MonkeyPatch) -> list[Sequence[Verdict]]:
    """Replace combine_verdicts by a stand-in that says "prohibited" and records its input."""
    seen: list[Sequence[Verdict]] = []

    def stand_in(verdicts: Sequence[Verdict]) -> Decision:
        seen.append(verdicts)
        return Decision(risk_class=RiskClass.PROHIBITED, needs_review=False, caused_by=[])

    monkeypatch.setattr(pipeline, "combine_verdicts", stand_in)
    return seen


# --- single nodes -------------------------------------------------------------------------


def test_each_node_returns_only_its_own_part(
    decide_prohibited: list[Sequence[Verdict]],
) -> None:
    answers = [verdict("emotions", "prohibited", "art-5-1-f"), verdict("other", "none")]
    nodes = make_nodes(EMOTION_FACTS, *answers)
    state: PipelineState = {"description": DESCRIPTION}

    facts = nodes.extract(state)
    assert facts == {"facts": EMOTION_FACTS}

    matches = nodes.rules({**state, **facts})
    assert list(matches) == ["matches"]
    assert [m.criterion_id for m in matches["matches"]] == ["emotions"]

    retrieval = nodes.retrieve({**state, **facts, **matches})
    assert list(retrieval) == ["retrieval"]
    assert [i.chunk.chunk_id for i in retrieval["retrieval"].chunks] == ["art-5-1-f", "hit-1"]

    answer = nodes.judge({**state, **retrieval})
    assert list(answer) == ["answer", "judge_usage"]
    assert answer["answer"].verdicts == answers

    verification = nodes.verify({**retrieval, **answer})
    assert list(verification) == ["verification"]
    assert verification["verification"].verdicts == answers

    assert list(nodes.combine(verification)) == ["decision"]
    assert decide_prohibited == [answers]


# --- the graph, with a stand-in for combine_verdicts --------------------------------------


def test_graph_result_has_the_full_trace(decide_prohibited: list[Sequence[Verdict]]) -> None:
    answers = [verdict("emotions", "prohibited", "art-5-1-f", "art-99"), verdict("other", "none")]

    result = run(EMOTION_FACTS, *answers)

    assert result.trace_id
    assert result.risk_class == RiskClass.PROHIBITED
    assert result.citations == ["art-5-1-f"]
    assert result.facts == EMOTION_FACTS
    assert [(m.criterion_id, m.status.value) for m in result.matches] == [("emotions", "triggered")]
    assert [(i.chunk.chunk_id, i.origin.value) for i in result.chunks] == [
        ("art-5-1-f", "rule"),
        ("hit-1", "search"),
    ]
    assert result.verification and result.judge_usage
    assert [v.criterion_id for v in result.verification.verdicts] == ["emotions", "other"]
    assert result.verification.removed_citations == {"emotions": ["art-99"]}
    assert result.judge_usage.model == "gpt-test"
    # The trace can be stored and read again.
    assert pipeline.PipelineResult.model_validate_json(result.model_dump_json()) == result


def test_every_run_has_its_own_trace_id(decide_prohibited: list[Sequence[Verdict]]) -> None:
    results = [run(EMOTION_FACTS, verdict("other", "none")) for _ in range(2)]

    assert results[0].trace_id != results[1].trace_id


def test_the_graph_asks_each_llm_step_once(decide_prohibited: list[Sequence[Verdict]]) -> None:
    extractor = FakeExtractor(EMOTION_FACTS)
    llm = ScriptedLLM(JudgeAnswer(verdicts=[]))
    nodes = Nodes(extractor, FakeRetriever({}), llm, [EMOTIONS], CHUNKS)

    pipeline.run_pipeline(DESCRIPTION, build_pipeline(nodes))

    assert extractor.descriptions == [DESCRIPTION]
    assert len(llm.calls) == 1


def test_langsmith_tracing_is_off_even_if_the_environment_turns_it_on(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(langsmith_utils, "get_env_var", lambda name, *args, **kwargs: "true")
    assert langsmith_utils.tracing_is_enabled()  # the setting is really on outside the pipeline
    seen: list[object] = []

    def stand_in(verdicts: Sequence[Verdict]) -> Decision:
        seen.append(langsmith_utils.tracing_is_enabled())
        return Decision(risk_class=RiskClass.MINIMAL, needs_review=False, caused_by=[])

    monkeypatch.setattr(pipeline, "combine_verdicts", stand_in)
    run(EMOTION_FACTS, verdict("other", "none"))

    assert seen == [False]


def test_two_unclear_verdicts_of_one_group_are_named_once() -> None:
    unclear = verdict("emotions", "unclear", "art-5-1-f", could_be=PossibleClass.PROHIBITED)
    contradiction = verdict("emotions", "none", "hit-1")

    result = run(EMOTION_FACTS, unclear, unclear, contradiction, verdict("other", "none"))

    assert result.caused_by == ["emotions"]
    assert result.citations == ["art-5-1-f"]


# --- final citations ----------------------------------------------------------------------

MIXED = [
    verdict("a", "high_risk", "anx-III-4-a", "art-6-2"),
    verdict("b", "high_risk", "art-6-2", "anx-III-3-b"),
    verdict("c", "unclear", "art-5-1-f", could_be=PossibleClass.PROHIBITED),
    verdict("d", "unclear", "art-50-1", could_be=PossibleClass.TRANSPARENCY),
    verdict("e", "none", "art-5-1-c"),
    verdict("other", "none", "art-95-1"),
]


@pytest.mark.parametrize(
    ("risk_class", "caused_by", "expected"),
    [
        (RiskClass.HIGH_RISK, [], ["anx-III-4-a", "art-6-2", "anx-III-3-b"]),
        (RiskClass.UNCLEAR, ["c"], ["art-5-1-f"]),
        (RiskClass.MINIMAL, [], ["art-95-1"]),
        (RiskClass.PROHIBITED, [], []),
    ],
)
def test_citations_come_from_the_verdicts_behind_the_decision(
    risk_class: RiskClass, caused_by: list[str], expected: list[str]
) -> None:
    result = Decision(risk_class=risk_class, needs_review=False, caused_by=caused_by)

    assert final_citations(result, MIXED) == expected


# --- the whole graph with the real combine_verdicts ---------------------------------------


def test_a_prohibited_case() -> None:
    result = run(
        EMOTION_FACTS, verdict("emotions", "prohibited", "art-5-1-f"), verdict("other", "none")
    )

    assert (result.risk_class, result.needs_review) == (RiskClass.PROHIBITED, False)
    assert result.citations == ["art-5-1-f"]


def test_a_minimal_case_without_a_rule_cites_the_default_provision() -> None:
    result = run(make_facts(), verdict("other", "none", "art-95-1"))

    assert result.matches == []
    assert (result.risk_class, result.needs_review) == (RiskClass.MINIMAL, False)
    assert result.citations == ["art-95-1"]
    assert result.default_citations == []  # the judge cited it


def test_a_minimal_case_without_a_citation_gets_the_default_one() -> None:
    result = run(make_facts(), verdict("other", "none"))

    assert result.risk_class == RiskClass.MINIMAL
    assert result.citations == result.default_citations == ["art-95-1"]


def test_only_minimal_cases_get_the_default_citation() -> None:
    result = run(
        EMOTION_FACTS, verdict("emotions", "prohibited", "art-5-1-f"), verdict("other", "none")
    )

    assert (result.citations, result.default_citations) == (["art-5-1-f"], [])


def test_an_invented_citation_sends_the_case_to_a_human() -> None:
    result = run(
        EMOTION_FACTS, verdict("emotions", "prohibited", "art-99"), verdict("other", "none")
    )

    assert (result.risk_class, result.needs_review) == (RiskClass.UNCLEAR, True)
    assert result.caused_by == ["emotions"]


def test_a_possible_rule_alone_does_not_cause_a_review() -> None:
    result = run(POSSIBLE_FACTS, verdict("emotions", "none"), verdict("other", "none", "art-95-1"))

    assert [m.status.value for m in result.matches] == ["possible"]
    assert (result.risk_class, result.needs_review) == (RiskClass.MINIMAL, False)


def test_an_unclear_verdict_on_a_possible_rule_causes_a_review() -> None:
    answer = verdict("emotions", "unclear", "art-5-1-f", could_be=PossibleClass.PROHIBITED)

    result = run(POSSIBLE_FACTS, answer, verdict("other", "none"))

    assert (result.risk_class, result.needs_review) == (RiskClass.UNCLEAR, True)
    assert result.caused_by == ["emotions"]
    assert result.citations == ["art-5-1-f"]


def test_the_group_other_can_find_a_class_that_no_rule_covers() -> None:
    result = run(make_facts(), verdict("other", "high_risk", "hit-1"))

    assert (result.risk_class, result.citations) == (RiskClass.HIGH_RISK, ["hit-1"])
