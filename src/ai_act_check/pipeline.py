"""Pipeline v1 as a LangGraph graph: extract -> rules -> retrieve -> judge -> verify -> combine.

The graph depends only on the ports, so tests pass in fakes and the eval real adapters. Only
"extract" and "judge" call an LLM.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise
from typing import TypedDict
from uuid import uuid4

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langsmith import tracing_context
from pydantic import BaseModel

from ai_act_check.corpus import Chunk
from ai_act_check.facts import ExtractedFacts
from ai_act_check.judge import PROMPT_VERSION, JudgeAnswer, build_groups, judge
from ai_act_check.ports import Extractor, LLMClient, LLMRefusedError, Retriever, Usage
from ai_act_check.refusals import MODEL_REFUSED
from ai_act_check.risk import RiskClass
from ai_act_check.rules import Criterion, CriterionMatch, match_criteria
from ai_act_check.targeted_retrieval import (
    DEFAULT_CHUNK_ID,
    RetrievalResult,
    RetrievedChunk,
    retrieve,
)
from ai_act_check.verdicts import OTHER, Decision, Verdict, VerdictClass, combine_verdicts
from ai_act_check.verify import Verification, verify_verdicts


class PipelineState(TypedDict, total=False):
    """What the nodes share. Every node returns only the keys it adds (`total=False`)."""

    trace_id: str
    description: str
    facts: ExtractedFacts
    matches: list[CriterionMatch]
    retrieval: RetrievalResult
    answer: JudgeAnswer
    judge_usage: Usage
    verification: Verification
    decision: Decision
    refused_step: str  # "extract" or "judge"; only if the model refused twice


type PipelineGraph = CompiledStateGraph[PipelineState, None, PipelineState, PipelineState]


class PipelineResult(BaseModel):
    """The final answer for one case, with everything that led to it."""

    trace_id: str
    risk_class: RiskClass
    needs_review: bool
    caused_by: list[str]  # if unclear: criterion ids of the verdicts that caused it
    citations: list[str]
    default_citations: list[str]  # the citations that this code added, not the judge
    facts: ExtractedFacts | None  # None if the model refused to extract them
    matches: list[CriterionMatch]
    chunks: list[RetrievedChunk]
    verification: Verification | None  # the checked verdicts; None if the model refused
    judge_usage: Usage | None  # None if the model refused
    reason: str | None = None  # `MODEL_REFUSED` if there is no answer, otherwise None
    refused_step: str | None = None  # "extract" or "judge"


@dataclass(frozen=True)
class Nodes:
    """The steps of the graph and the parts they need."""

    extractor: Extractor
    retriever: Retriever
    llm: LLMClient
    criteria: list[Criterion]
    chunks_by_id: Mapping[str, Chunk]
    prompt_version: str = PROMPT_VERSION  # which judge prompt to use

    def extract(self, state: PipelineState) -> PipelineState:
        """Read the facts out of the description."""
        try:
            return {"facts": self.extractor.extract(state["description"])}
        except LLMRefusedError:
            return _refused("extract")

    def rules(self, state: PipelineState) -> PipelineState:
        """Find the rules that match the facts."""
        return {"matches": match_criteria(state["facts"], self.criteria)}

    def retrieve(self, state: PipelineState) -> PipelineState:
        """Collect the provisions of the matched rules and the search hits."""
        retrieval = retrieve(
            state["description"],
            state["facts"],
            state["matches"],
            self.chunks_by_id,
            self.retriever,
        )
        return {"retrieval": retrieval}

    def judge(self, state: PipelineState) -> PipelineState:
        """Ask the LLM for one verdict per group."""
        groups = build_groups(state["retrieval"])
        try:
            answer, usage = judge(state["description"], groups, self.llm, self.prompt_version)
        except LLMRefusedError:
            return _refused("judge")
        return {"answer": answer, "judge_usage": usage}

    def verify(self, state: PipelineState) -> PipelineState:
        """Check the verdicts and their citations."""
        groups = build_groups(state["retrieval"])
        return {"verification": verify_verdicts(state["answer"].verdicts, groups)}

    def combine(self, state: PipelineState) -> PipelineState:
        """Combine the verdicts into the final decision."""
        return {"decision": combine_verdicts(state["verification"].verdicts)}


def _refused(step: str) -> PipelineState:
    """What a node returns if the model refused twice: a human has to decide."""
    decision = Decision(risk_class=RiskClass.UNCLEAR, needs_review=True, caused_by=[])
    return {"decision": decision, "refused_step": step}


def build_pipeline(nodes: Nodes) -> PipelineGraph:
    """Connect the nodes one after another. A refusal ends the graph early."""
    steps = {
        "extract": nodes.extract,
        "rules": nodes.rules,
        "retrieve": nodes.retrieve,
        "judge": nodes.judge,
        "verify": nodes.verify,
        "combine": nodes.combine,
    }
    graph = StateGraph(PipelineState)
    for name, step in steps.items():
        graph.add_node(name, step)
    graph.add_edge(START, "extract")
    for name, following in pairwise([*steps, END]):
        if name in ("extract", "judge"):  # the steps that ask the model
            graph.add_conditional_edges(name, _next_step(following), [following, END])
        else:
            graph.add_edge(name, following)
    return graph.compile()


def _next_step(following: str) -> Callable[[PipelineState], str]:
    """Return the choice after a step that asks the model: go on, or end after a refusal."""
    return lambda state: END if "refused_step" in state else following


def run_pipeline(description: str, pipeline: PipelineGraph) -> PipelineResult:
    """Classify one use-case description and return the decision with its trace."""
    # LangGraph sends every run to LangSmith, an outside service, if LANGSMITH_TRACING is set.
    # Descriptions must not leave this system, so it is always off here.
    with tracing_context(enabled=False):
        state = pipeline.invoke({"trace_id": str(uuid4()), "description": description})
    decision: Decision = state["decision"]
    verification: Verification | None = state.get("verification")
    judged = final_citations(decision, verification.verdicts if verification else [])
    default = default_citations(decision.risk_class, judged)
    return PipelineResult(
        trace_id=state["trace_id"],
        risk_class=decision.risk_class,
        needs_review=decision.needs_review,
        caused_by=list(dict.fromkeys(decision.caused_by)),
        citations=judged + default,
        default_citations=default,
        facts=state.get("facts"),
        matches=state.get("matches", []),
        chunks=state["retrieval"].chunks if "retrieval" in state else [],
        verification=verification,
        judge_usage=state.get("judge_usage"),
        reason=MODEL_REFUSED if "refused_step" in state else None,
        refused_step=state.get("refused_step"),
    )


def final_citations(decision: Decision, verdicts: Sequence[Verdict]) -> list[str]:
    """Return the citations of the verdicts behind the decision, without duplicates.

    - unclear: the verdicts that caused it.
    - minimal: the group `other`, because the rules only say what does not apply.
    - any other class: the verdicts with that class.
    """
    if decision.risk_class == RiskClass.UNCLEAR:
        unclear = [v for v in verdicts if v.risk_class == VerdictClass.UNCLEAR]
        used = [v for v in unclear if v.criterion_id in decision.caused_by]
    elif decision.risk_class == RiskClass.MINIMAL:
        used = [v for v in verdicts if v.criterion_id == OTHER]
    else:
        used = [v for v in verdicts if v.risk_class.value == decision.risk_class.value]
    return list(dict.fromkeys(citation for verdict in used for citation in verdict.citations))


def default_citations(risk_class: RiskClass, citations: Sequence[str]) -> list[str]:
    """Return what to add to the judge's citations: `DEFAULT_CHUNK_ID` if the class is minimal.

    No provision makes a system minimal, so the judge has nothing to cite. Art. 95(1), voluntary
    codes of conduct, applies to these systems. Empty if the judge already cited it.
    """
    if risk_class == RiskClass.MINIMAL and DEFAULT_CHUNK_ID not in citations:
        return [DEFAULT_CHUNK_ID]
    return []
