"""Tests for eval outcomes: both pipelines, the statistics, and saving and continuing."""

import threading
import time
from pathlib import Path

import pytest
from fakes import ScriptedLLM
from test_pipeline import EMOTION_FACTS, FakeExtractor, verdict
from test_rules import make_facts
from test_run_eval import CASES, make_answer
from test_targeted_retrieval import FakeRetriever, make_chunk

from ai_act_check.judge import SYSTEM_PROMPTS, JudgeAnswer
from ai_act_check.pipeline import Nodes, PipelineResult, build_pipeline, run_pipeline
from ai_act_check.risk import RiskClass
from ai_act_check.rules import Criterion
from ai_act_check.verdicts import PossibleClass, Verdict
from evals import outcomes
from evals.outcomes import Outcome, OutcomeStore, baseline_classifier, pipeline_classifier
from evals.run_eval import run_many
from evals.schema import GoldenCase

SETUP = {"pipeline": "v1", "deployment": "dep", "code": "abc"}


def emotions() -> Criterion:
    return Criterion(
        id="emotions",
        when={"infers_emotions": "true"},
        main="infers_emotions",
        search_phrase="infer emotions",
        search_phrase_status="draft",
        check_chunks=["art-5-1-f"],
        source="test",
        review_status="draft",
    )


def run_v1(*verdicts: Verdict) -> PipelineResult:
    """Run the pipeline with fakes; the rule `emotions` always matches."""
    nodes = Nodes(
        extractor=FakeExtractor(EMOTION_FACTS),
        retriever=FakeRetriever({"": ["hit-1"]}),
        llm=ScriptedLLM(JudgeAnswer(verdicts=list(verdicts))),
        criteria=[emotions()],
        chunks_by_id={"art-5-1-f": make_chunk("art-5-1-f")},
    )
    return run_pipeline("Text", build_pipeline(nodes))


def outcome_of(*verdicts: Verdict) -> Outcome:
    return outcomes.pipeline_outcome("c1", run_v1(*verdicts), [])


def test_pipeline_outcome_has_the_prediction_and_the_deciding_reason() -> None:
    outcome = outcome_of(verdict("emotions", "prohibited", "art-5-1-f"), verdict("other", "none"))

    assert outcome.prediction.predicted_class == RiskClass.PROHIBITED
    assert outcome.prediction.cited_articles == ["art-5-1-f"]
    assert outcome.prediction.retrieved_articles == ["art-5-1-f", "hit-1"]
    assert outcome.prediction.flagged is False
    assert outcome.reasoning == "[emotions] Why."
    assert [v.criterion_id for v in outcome.verdicts] == ["emotions", "other"]


def test_stats_count_what_the_code_corrected() -> None:
    stats = outcome_of(verdict("emotions", "unclear", "art-98", "art-99")).stats

    assert stats is not None
    assert stats.removed_citations == 2
    assert stats.missing_verdicts == 1  # other
    assert stats.missing_could_be == 1  # emotions


@pytest.mark.parametrize(
    ("rule", "other", "changed", "review"),
    [
        # `other` agrees or adds nothing.
        (verdict("emotions", "high_risk", "hit-1"), verdict("other", "none"), False, False),
        (
            verdict("emotions", "high_risk", "hit-1"),
            verdict("other", "transparency", "hit-1"),
            False,
            False,
        ),
        # `other` finds a class that no rule found.
        (verdict("emotions", "none"), verdict("other", "high_risk", "hit-1"), True, False),
        # `other` alone sends the case to a human.
        (
            verdict("emotions", "none"),
            verdict("other", "unclear", could_be=PossibleClass.HIGH_RISK),
            True,
            True,
        ),
        # The rule already sends the case to a human.
        (
            verdict("emotions", "unclear", could_be=PossibleClass.PROHIBITED),
            verdict("other", "unclear", could_be=PossibleClass.PROHIBITED),
            False,
            False,
        ),
    ],
)
def test_stats_say_what_the_group_other_changed_alone(
    rule: Verdict, other: Verdict, changed: bool, review: bool
) -> None:
    stats = outcome_of(rule, other).stats

    assert stats is not None
    assert (stats.other_changed_class, stats.other_caused_review) == (changed, review)


def test_pipeline_classifier_records_the_usage_of_both_llm_calls() -> None:
    llm = ScriptedLLM(EMOTION_FACTS, JudgeAnswer(verdicts=[]))
    classifier = pipeline_classifier(llm, FakeRetriever({}))

    outcome = classifier(CASES[0])

    assert len(outcome.usages) == 2
    assert outcome.prediction.case_id == "c1"
    assert outcome.stats is not None


def test_pipeline_classifier_uses_the_prompt_version_and_marks_the_default_citation() -> None:
    llm = ScriptedLLM(make_facts(), JudgeAnswer(verdicts=[verdict("other", "none")]))

    outcome = pipeline_classifier(llm, FakeRetriever({}), prompt_version="v1")(CASES[0])

    assert llm.calls[1][0] == SYSTEM_PROMPTS["v1"]
    assert outcome.prediction.predicted_class == RiskClass.MINIMAL
    assert outcome.prediction.cited_articles == outcome.default_citations == ["art-95-1"]


# --- saving and continuing ----------------------------------------------------------------


def test_a_stopped_eval_continues_without_repeating_cases(tmp_path: Path) -> None:
    path = tmp_path / "raw" / "x.jsonl"
    answer = make_answer(RiskClass.MINIMAL, [])
    first = ScriptedLLM(answer, answer)  # the third call fails
    with pytest.raises(IndexError):
        classifier = baseline_classifier(first, FakeRetriever({}))
        run_many(CASES, classifier, n_runs=1, store=OutcomeStore(path, SETUP, resume=False))

    second = ScriptedLLM(make_answer(RiskClass.PROHIBITED, []))
    store = OutcomeStore(path, SETUP, resume=True)
    runs = run_many(CASES, baseline_classifier(second, FakeRetriever({})), 1, store=store)

    assert len(second.calls) == 1
    assert [r.prediction.predicted_class.value for r in runs[0]] == [
        "minimal",
        "minimal",
        "prohibited",
    ]
    assert len(outcomes.read_outcomes(path)[1]) == 3


def test_finished_cases_are_saved_even_if_an_earlier_one_fails(tmp_path: Path) -> None:
    others_done = threading.Barrier(2, timeout=5)

    def classifier(gold: GoldenCase) -> Outcome:
        if gold.id == "c1":
            others_done.wait()  # fail only after c2 has finished
            raise RuntimeError("no connection")
        outcome = baseline_classifier(
            ScriptedLLM(make_answer(RiskClass.MINIMAL, [])), FakeRetriever({})
        )(gold)
        others_done.wait()
        return outcome

    store = OutcomeStore(tmp_path / "x.jsonl", SETUP, resume=False)
    with pytest.raises(RuntimeError, match="no connection"):
        run_many(CASES[:2], classifier, n_runs=1, workers=2, store=store)

    assert list(outcomes.read_outcomes(store.path)[1]) == [(1, "c2")]


def test_resume_ignores_a_line_cut_off_by_a_crash(tmp_path: Path) -> None:
    path = tmp_path / "x.jsonl"
    store = OutcomeStore(path, SETUP, resume=False)
    outcome = outcome_of(verdict("emotions", "none"), verdict("other", "none"))
    store.add(1, outcome)
    with path.open("a") as file:
        file.write('{"run": 2, "outc')

    OutcomeStore(path, SETUP, resume=True).add(2, outcome)

    saved = outcomes.read_outcomes(path)[1]
    assert saved == {(1, "c1"): outcome, (2, "c1"): outcome}


def test_an_existing_file_needs_resume(tmp_path: Path) -> None:
    OutcomeStore(tmp_path / "x.jsonl", SETUP, resume=False)

    with pytest.raises(ValueError, match="--resume"):
        OutcomeStore(tmp_path / "x.jsonl", SETUP, resume=False)


def test_resume_refuses_another_setup(tmp_path: Path) -> None:
    OutcomeStore(tmp_path / "x.jsonl", SETUP, resume=False)

    with pytest.raises(ValueError, match="another setup"):
        OutcomeStore(tmp_path / "x.jsonl", SETUP | {"code": "changed"}, resume=True)


def test_several_workers_keep_every_answer_with_its_case() -> None:
    def classifier(gold: GoldenCase) -> Outcome:
        time.sleep(0.02 if gold.id == "c1" else 0)  # c1 finishes last
        llm = ScriptedLLM(make_answer(RiskClass.MINIMAL, [f"cited by {gold.id}"]))
        return baseline_classifier(llm, FakeRetriever({}))(gold)

    runs = run_many(CASES, classifier, n_runs=4, workers=3)

    expected = [["cited by c1"], ["cited by c2"], ["cited by c3"]]
    assert [[r.prediction.cited_articles for r in run] for run in runs] == [expected] * 4


def test_a_failed_case_stops_the_eval_with_its_error() -> None:
    calls: list[str] = []

    def classifier(gold: GoldenCase) -> Outcome:
        calls.append(gold.id)
        time.sleep(0.01)  # the other cases are still waiting when the first one fails
        raise RuntimeError("model not found")

    n_runs = 10
    errors: list[BaseException] = []

    def run() -> None:
        try:
            run_many(CASES, classifier, n_runs)
        except RuntimeError as error:
            errors.append(error)

    thread = threading.Thread(target=run, daemon=True)  # a hang fails the test, not the suite
    thread.start()
    thread.join(timeout=5)

    assert not thread.is_alive(), "run_many still waits after a failed case"
    assert [str(error) for error in errors] == ["model not found"]
    assert len(calls) < n_runs * len(CASES)
