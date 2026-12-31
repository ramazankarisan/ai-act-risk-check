"""Tests for refusals: ask once more, then a human decides. The eval counts them."""

from datetime import UTC, datetime

import pytest
from fakes import ScriptedLLM
from pydantic import BaseModel
from test_run_eval import CASES, table_row
from test_targeted_retrieval import FakeRetriever, make_chunk, make_facts

from ai_act_check.baseline import BaselineAnswer
from ai_act_check.extractor import LLMExtractor
from ai_act_check.judge import JudgeAnswer
from ai_act_check.pipeline import Nodes, PipelineResult, build_pipeline, run_pipeline
from ai_act_check.ports import LLMError, LLMRefusedError, Usage
from ai_act_check.refusals import MODEL_REFUSED
from ai_act_check.risk import RiskClass
from ai_act_check.verdicts import Verdict, VerdictClass
from evals import compare, run_eval
from evals.outcomes import Classifier, Outcome, baseline_classifier, pipeline_classifier

USAGE = Usage(model="gpt-test", input_tokens=9, output_tokens=1, latency_ms=1.0)
REFUSED = LLMRefusedError("refused by the model", USAGE)
FACTS = make_facts()
NOTHING_FOUND = JudgeAnswer(
    verdicts=[
        Verdict(
            criterion_id="other",
            risk_class=VerdictClass.NONE,
            could_be=None,
            citations=[],
            reason="Why.",
        )
    ]
)


def run(llm: ScriptedLLM) -> PipelineResult:
    chunks = {"art-95-1": make_chunk("art-95-1")}
    nodes = Nodes(LLMExtractor(llm), FakeRetriever({}), llm, [], chunks)
    return run_pipeline("Text", build_pipeline(nodes))


@pytest.mark.parametrize(
    "answers", [(REFUSED, FACTS, NOTHING_FOUND), (FACTS, REFUSED, NOTHING_FOUND)]
)
def test_the_second_try_can_work(answers: tuple[BaseModel | Exception, ...]) -> None:
    llm = ScriptedLLM(*answers)

    result = run(llm)

    assert len(llm.calls) == 3
    assert (result.risk_class, result.needs_review) == (RiskClass.MINIMAL, False)
    assert (result.reason, result.refused_step) == (None, None)


def test_a_repeated_refusal_to_extract_sends_the_case_to_a_human() -> None:
    llm = ScriptedLLM(REFUSED, REFUSED)

    result = run(llm)

    assert len(llm.calls) == 2  # the judge is not asked
    assert llm.calls[0] == llm.calls[1]
    assert (result.risk_class, result.needs_review) == (RiskClass.UNCLEAR, True)
    assert (result.reason, result.refused_step) == ("model refused", "extract")
    assert (result.facts, result.citations, result.chunks) == (None, [], [])


def test_a_repeated_refusal_to_judge_keeps_the_facts_and_chunks() -> None:
    result = run(ScriptedLLM(FACTS, REFUSED, REFUSED))

    assert (result.risk_class, result.needs_review) == (RiskClass.UNCLEAR, True)
    assert (result.reason, result.refused_step) == ("model refused", "judge")
    assert result.facts is not None
    assert [item.chunk.chunk_id for item in result.chunks] == ["art-95-1"]
    assert result.verification is None


def test_other_errors_are_not_asked_again() -> None:
    llm = ScriptedLLM(LLMError("no connection"))

    with pytest.raises(LLMError, match="no connection"):
        run(llm)

    assert len(llm.calls) == 1


# --- the eval -----------------------------------------------------------------------------


def run_cases(classifier: Classifier, n_runs: int) -> tuple[list[run_eval.CaseRun], str]:
    """Run one case several times. Returns its runs and the refusals part of the report."""
    runs = [run[0] for run in run_eval.run_many(CASES[:1], classifier, n_runs)]
    return runs, run_eval._refusals_section([runs])


def test_the_eval_goes_on_and_counts_every_refusal() -> None:
    llm = ScriptedLLM(
        *(FACTS, REFUSED, NOTHING_FOUND),  # run 1: the second try works
        *(REFUSED, REFUSED),  # run 2: no answer
        *(FACTS, NOTHING_FOUND),  # run 3: no refusal
    )

    runs, section = run_cases(pipeline_classifier(llm, FakeRetriever({})), n_runs=3)

    outcomes = [r.outcome for r in runs]
    assert [outcome.refusals for outcome in outcomes] == [1, 2, 0]
    assert [len(outcome.usages) for outcome in outcomes] == [3, 2, 2]  # refused calls cost too
    assert outcomes[1].reasoning == MODEL_REFUSED
    assert outcomes[1].prediction.predicted_class == RiskClass.UNCLEAR
    assert outcomes[1].prediction.flagged
    assert table_row(section, "c1") == ["c1", "3", "2/3", "1/3"]


def test_the_baseline_eval_goes_on_too() -> None:
    answer = BaselineAnswer(
        risk_class=RiskClass.MINIMAL, cited_chunk_ids=[], needs_review=False, reasoning="Why."
    )
    llm = ScriptedLLM(REFUSED, REFUSED, REFUSED, answer)

    runs, section = run_cases(baseline_classifier(llm, FakeRetriever({"": ["hit-1"]})), n_runs=2)

    assert table_row(section, "c1") == ["c1", "3", "2/2", "1/2"]
    assert [len(r.outcome.usages) for r in runs] == [2, 2]
    assert runs[0].prediction.retrieved_articles == ["hit-1"]


def test_the_report_says_if_nothing_was_refused_or_counted() -> None:
    llm = ScriptedLLM(FACTS, NOTHING_FOUND)

    [case], section = run_cases(pipeline_classifier(llm, FakeRetriever({})), n_runs=1)
    old = run_eval.CaseRun(case.gold, case.outcome.model_copy(update={"refusals": None}))

    assert case.outcome.refusals == 0
    assert "never refused" in section
    assert "Not counted" in run_eval._refusals_section([[old]])


def test_a_blocked_prompt_without_usage_is_counted() -> None:
    blocked = LLMRefusedError("blocked by a filter: content_filter")
    llm = ScriptedLLM(FACTS, blocked, blocked)

    [case], _section = run_cases(pipeline_classifier(llm, FakeRetriever({})), n_runs=1)

    assert case.outcome.refusals == 2
    assert len(case.outcome.usages) == 1
    assert case.prediction.retrieved_articles == ["art-95-1"]


def test_the_reports_show_the_refusals() -> None:
    llm = ScriptedLLM(FACTS, REFUSED, REFUSED)
    runs = run_eval.run_many(CASES[1:2], pipeline_classifier(llm, FakeRetriever({})), n_runs=1)
    old_outcome = Outcome.model_validate(runs[0][0].outcome.model_dump(exclude={"refusals"}))
    old = [[run_eval.CaseRun(CASES[1], old_outcome)]]

    report = run_eval.build_report(runs, "foundry", "d", datetime(2026, 1, 2, tzinfo=UTC))
    comparison = compare.build_report(old, runs, ("old", "new"), ("v1", "v1.2"))

    assert table_row(report.split("## Refusals")[1], "c2") == ["c2", "2", "1/1", "1/1"]
    assert run_eval.USAGE_NOTE in report
    assert run_eval.USAGE_NOTE in comparison
    assert "- Refused calls: not counted and 2 (1 case runs without an answer)." in comparison
