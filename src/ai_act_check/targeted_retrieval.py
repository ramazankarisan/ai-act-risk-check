"""Targeted retrieval: the provisions named by the matched rules, then search hits.

The rules know which provisions to read, so their chunks always come first and are never cut.
Search fills the remaining places. Not connected to the baseline yet.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from itertools import zip_longest

from ai_act_check.corpus import Chunk
from ai_act_check.facts import UNKNOWN, ExtractedFacts
from ai_act_check.ports import Retriever
from ai_act_check.rules import CriterionMatch, MatchStatus

MAX_CHUNKS = 12

# Facts in free text that are part of every query of a matched rule.
KEY_FACTS = ("purpose", "affected_persons", "data_types")


class ChunkOrigin(StrEnum):
    """Where a chunk came from. A chunk found by both a rule and a search counts as "rule"."""

    RULE = "rule"
    SEARCH = "search"


@dataclass(frozen=True)
class RetrievedChunk:
    """One chunk to pass on, with its origin."""

    chunk: Chunk
    origin: ChunkOrigin


@dataclass(frozen=True)
class RetrievalResult:
    """The chunks to pass on, and everything the search returned (only for measuring)."""

    chunks: list[RetrievedChunk]
    raw_hits: list[Chunk]  # before duplicates and rule chunks are removed


def retrieve(
    description: str,
    facts: ExtractedFacts,
    matches: Sequence[CriterionMatch],
    chunks_by_id: Mapping[str, Chunk],
    retriever: Retriever,
) -> RetrievalResult:
    """Return the chunks of the matched rules, then search hits, without duplicates.

    Order: chunks of triggered rules, chunks of possible rules, search hits. Rule chunks are
    never cut, so there can be more than `MAX_CHUNKS`. Search hits are added only until
    `MAX_CHUNKS` is reached.
    """
    ordered = triggered_first(matches)
    # A dict keeps the order in which keys are added, so it removes duplicates in place.
    found = {
        chunk_id: RetrievedChunk(chunks_by_id[chunk_id], ChunkOrigin.RULE)
        for match in ordered
        for chunk_id in match.check_chunks
    }
    raw_hits = search_hits(build_queries(description, facts, ordered), retriever)
    for chunk in raw_hits:
        if len(found) >= MAX_CHUNKS:
            break
        # setdefault adds the chunk only if its id is not there yet, so a hit that is already
        # a rule chunk uses up no place.
        found.setdefault(chunk.chunk_id, RetrievedChunk(chunk, ChunkOrigin.SEARCH))
    return RetrievalResult(list(found.values()), raw_hits)


def triggered_first(matches: Sequence[CriterionMatch]) -> list[CriterionMatch]:
    """Put triggered matches before possible ones; otherwise keep the order."""
    return sorted(matches, key=lambda match: match.status != MatchStatus.TRIGGERED)


def build_queries(
    description: str, facts: ExtractedFacts, matches: Sequence[CriterionMatch]
) -> list[str]:
    """Return one query per match, or the whole description if there is no match.

    A query is the search phrase of the rule plus the key facts.
    """
    if not matches:
        return [description]
    key_facts = key_facts_text(facts)
    return [f"{match.search_phrase} {key_facts}".strip() for match in matches]


def key_facts_text(facts: ExtractedFacts) -> str:
    """Join the values of the key facts, without unknown ones."""
    values = [getattr(facts, name).value for name in KEY_FACTS]
    return " ".join(value for value in values if value != UNKNOWN)


def search_hits(queries: Sequence[str], retriever: Retriever) -> list[Chunk]:
    """Search every query and take turns: all best hits, then all second-best hits, and so on.

    Every query asks for `MAX_CHUNKS` hits: enough to fill the places even if some of them
    are already there as rule chunks. The result can contain duplicates.
    """
    hits_per_query = [retriever.search(query, top_k=MAX_CHUNKS) for query in queries]
    # zip_longest groups the hits by rank and fills shorter lists with None.
    by_rank = zip_longest(*hits_per_query)
    return [chunk for rank in by_rank for chunk in rank if chunk is not None]
