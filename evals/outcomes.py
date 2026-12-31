"""Run one golden case through a pipeline and keep the result in a common form.

Both pipelines (v0: baseline, v1: LangGraph) give an `Outcome`, so the same report code works
for both. Outcomes are saved one by one, so a stopped eval can continue.
"""

import json
from collections.abc import Callable, Mapping
from pathlib import Path

from pydantic import BaseModel, Field

from ai_act_check.baseline import classify
from ai_act_check.corpus import load_corpus
from ai_act_check.extractor import LLMExtractor
from ai_act_check.judge import PROMPT_VERSION
from ai_act_check.pipeline import (
    Nodes,
    PipelineResult,
    build_pipeline,
    default_citations,
    run_pipeline,
)
from ai_act_check.ports import LLMClient, LLMRefusedError, Retriever, Usage
from ai_act_check.refusals import MODEL_REFUSED
from ai_act_check.risk import RiskClass
from ai_act_check.verdicts import OTHER, Verdict, combine_verdicts
from evals.criteria import load_criteria
from evals.schema import GoldenCase, Prediction


class PipelineStats(BaseModel):
    """What pipeline v1 had to correct in one case, and what the group `other` changed."""

    removed_citations: int  # citations that were not in the prompt
    missing_verdicts: int
    missing_could_be: int
    other_changed_class: bool  # without `other`, the final class would be different
    other_caused_review: bool  # without `other`, no human would be needed


class Outcome(BaseModel):
    """The result of one case in one run."""

    prediction: Prediction
    reasoning: str
    usages: list[Usage]  # one per LLM call
    stats: PipelineStats | None = None  # only for pipeline v1
    verdicts: list[Verdict] = Field(default_factory=list)  # all of them; only for pipeline v1
    default_citations: list[str] = Field(default_factory=list)  # cited by the code, not the judge
    refusals: int | None = None  # refused LLM calls, also if the second try worked; old: None


type Classifier = Callable[[GoldenCase], Outcome]


class UsageRecorder:
    """An `LLMClient` that passes every call on, keeps its usage and counts the refusals."""

    def __init__(self, llm: LLMClient) -> None:
        """Wrap a real or fake client."""
        self._llm = llm
        self.usages: list[Usage] = []
        self.refusals = 0

    def complete_json[T: BaseModel](
        self, system: str, user: str, schema: type[T]
    ) -> tuple[T, Usage]:
        """Call the wrapped client and remember the usage, also of a refused call."""
        try:
            answer, usage = self._llm.complete_json(system, user, schema)
        except LLMRefusedError as error:
            self.refusals += 1
            if error.usage:
                self.usages.append(error.usage)
            raise
        self.usages.append(usage)
        return answer, usage


def baseline_classifier(llm: LLMClient, retriever: Retriever, top_k: int = 8) -> Classifier:
    """Pipeline v0: one search and one LLM call."""

    def run(gold: GoldenCase) -> Outcome:
        recorder = UsageRecorder(llm)
        try:
            result = classify(gold.description, recorder, retriever, top_k=top_k)
        except LLMRefusedError:
            retrieved = [c.chunk_id for c in retriever.search(gold.description, top_k=top_k)]
            outcome = refused_outcome(gold.id, recorder.usages, retrieved)
            return outcome.model_copy(update={"refusals": recorder.refusals})
        prediction = Prediction(
            case_id=gold.id,
            predicted_class=result.answer.risk_class,
            cited_articles=result.answer.cited_chunk_ids,
            flagged=result.answer.needs_review,
            retrieved_articles=result.retrieved_ids,
        )
        return Outcome(
            prediction=prediction,
            reasoning=result.answer.reasoning,
            usages=recorder.usages,
            refusals=recorder.refusals,
        )

    return run


def pipeline_classifier(
    llm: LLMClient, retriever: Retriever, prompt_version: str = PROMPT_VERSION
) -> Classifier:
    """Pipeline v1: the LangGraph graph with the reviewed criteria map and one judge prompt."""
    criteria = load_criteria()
    chunks_by_id = {chunk.chunk_id: chunk for chunk in load_corpus()}

    def run(gold: GoldenCase) -> Outcome:
        recorder = UsageRecorder(llm)  # a new one per case, so cases can run at the same time
        extractor = LLMExtractor(recorder)
        nodes = Nodes(extractor, retriever, recorder, criteria, chunks_by_id, prompt_version)
        result = run_pipeline(gold.description, build_pipeline(nodes))
        outcome = pipeline_outcome(gold.id, result, recorder.usages)
        return outcome.model_copy(update={"refusals": recorder.refusals})

    return run


def pipeline_outcome(case_id: str, result: PipelineResult, usages: list[Usage]) -> Outcome:
    """Turn a pipeline result into an outcome. The reasoning is that of the deciding verdicts."""
    verification = result.verification
    if verification is None:
        return refused_outcome(case_id, usages, [item.chunk.chunk_id for item in result.chunks])
    deciding = [
        verdict
        for verdict in verification.verdicts
        if verdict.criterion_id in result.caused_by
        or verdict.risk_class.value == result.risk_class.value
    ]
    without_other = combine_verdicts([v for v in verification.verdicts if v.criterion_id != OTHER])
    return Outcome(
        prediction=Prediction(
            case_id=case_id,
            predicted_class=result.risk_class,
            cited_articles=result.citations,
            flagged=result.needs_review,
            retrieved_articles=[item.chunk.chunk_id for item in result.chunks],
        ),
        reasoning=" ".join(f"[{v.criterion_id}] {v.reason}" for v in deciding)
        or "No verdict has a class.",
        usages=usages,
        verdicts=verification.verdicts,
        default_citations=result.default_citations,
        stats=PipelineStats(
            removed_citations=sum(len(ids) for ids in verification.removed_citations.values()),
            missing_verdicts=len(verification.missing_verdicts),
            missing_could_be=len(verification.missing_could_be),
            other_changed_class=without_other.risk_class != result.risk_class,
            other_caused_review=result.needs_review and not without_other.needs_review,
        ),
    )


def with_default_citations(outcome: Outcome) -> Outcome:
    """Add the default citation to a saved outcome of pipeline v1 from before it existed."""
    prediction = outcome.prediction
    if outcome.stats is None:  # pipeline v0 has no default citation
        return outcome
    added = default_citations(prediction.predicted_class, prediction.cited_articles)
    if not added:
        return outcome
    cited = prediction.model_copy(update={"cited_articles": prediction.cited_articles + added})
    return outcome.model_copy(update={"prediction": cited, "default_citations": added})


def refused_outcome(case_id: str, usages: list[Usage], retrieved: list[str]) -> Outcome:
    """The outcome of a case that the model refused twice: unclear, and a human decides."""
    prediction = Prediction(
        case_id=case_id,
        predicted_class=RiskClass.UNCLEAR,
        flagged=True,
        retrieved_articles=retrieved,
    )
    return Outcome(prediction=prediction, reasoning=MODEL_REFUSED, usages=usages)


class OutcomeStore:
    """Saves outcomes as JSON lines. The first line says which setup they belong to."""

    def __init__(self, path: Path, setup: dict[str, str], resume: bool) -> None:
        """Start a new file, or continue one with the same setup if `resume` is true."""
        self.path = path
        self.done: dict[tuple[int, str], Outcome] = {}
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            self._write_line(setup, mode="w")
            return
        if not resume:
            raise ValueError(f"{path} exists; continue it with --resume or delete it")
        saved_setup, self.done = read_outcomes(path)
        if saved_setup != setup:
            raise ValueError(f"{path} belongs to another setup: {saved_setup}, now {setup}")
        # Write the file again, so that a last line cut off by a crash is gone.
        self._write_line(setup, mode="w")
        for (run, _case_id), outcome in self.done.items():
            self._write_outcome(run, outcome)

    def add(self, run: int, outcome: Outcome) -> None:
        """Append one outcome to the file."""
        self.done[run, outcome.prediction.case_id] = outcome
        self._write_outcome(run, outcome)

    def _write_outcome(self, run: int, outcome: Outcome) -> None:
        self._write_line({"run": run, "outcome": outcome.model_dump(mode="json")}, mode="a")

    def _write_line(self, content: Mapping[str, object], mode: str) -> None:
        with self.path.open(mode, encoding="utf-8") as file:
            file.write(json.dumps(content) + "\n")


def read_outcomes(path: Path) -> tuple[dict[str, str], dict[tuple[int, str], Outcome]]:
    """Read a saved file: its setup, and the outcomes by (run, case id).

    A last line without a line break was cut off by a crash and is ignored.
    """
    text = path.read_text(encoding="utf-8")
    first, *lines = text[: text.rfind("\n") + 1].splitlines()
    outcomes = {}
    for line in lines:
        raw = json.loads(line)
        outcome = Outcome.model_validate(raw["outcome"])
        outcomes[raw["run"], outcome.prediction.case_id] = outcome
    return json.loads(first), outcomes
