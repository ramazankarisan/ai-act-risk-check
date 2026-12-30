"""Tests for targeted retrieval, with a fake retriever (no BM25, no LLM)."""

import pytest

from ai_act_check.corpus import Chunk
from ai_act_check.facts import ExtractedFacts
from ai_act_check.rules import CriterionMatch, MatchStatus
from ai_act_check.targeted_retrieval import DEFAULT_CHUNK_ID, MAX_CHUNKS, retrieve

DESCRIPTION = "A bakery forecasts how many loaves it will sell."


def make_chunk(chunk_id: str) -> Chunk:
    """Build a small hand-made chunk."""
    return Chunk(
        chunk_id=chunk_id,
        kind="article",
        text=f"text of {chunk_id}",
        source_url="https://example.test",
        source_version="test",
    )


class FakeRetriever:
    """Returns the hits of the first key that is part of the query; records every search."""

    def __init__(self, hits: dict[str, list[str]]) -> None:
        self.hits = hits
        self.queries: list[str] = []

    def search(self, query: str, top_k: int = 8) -> list[Chunk]:
        self.queries.append(query)
        for key, ids in self.hits.items():
            if key in query:
                return [make_chunk(chunk_id) for chunk_id in ids][:top_k]
        return []


def make_facts(**values: tuple[str, float]) -> ExtractedFacts:
    """Build facts where everything is unknown except the given (value, confidence) pairs."""

    def fact(name: str) -> dict[str, object]:
        value, confidence = values.get(name, ("unknown", 1.0))
        return {"value": value, "confidence": confidence, "evidence": ""}

    raw: dict[str, object] = {name: fact(name) for name in ExtractedFacts.model_fields}
    return ExtractedFacts.model_validate(raw | {"domains": [fact("domains")]})


def match(status: MatchStatus, *chunk_ids: str) -> CriterionMatch:
    """Build a match named after its first chunk: id "rule-a", phrase "phrase of a"."""
    return CriterionMatch(
        criterion_id=f"rule-{chunk_ids[0]}",
        status=status,
        search_phrase=f"phrase of {chunk_ids[0]}",
        check_chunks=list(chunk_ids),
    )


def triggered(*chunk_ids: str) -> CriterionMatch:
    return match(MatchStatus.TRIGGERED, *chunk_ids)


def possible(*chunk_ids: str) -> CriterionMatch:
    return match(MatchStatus.POSSIBLE, *chunk_ids)


def run(
    matches: list[CriterionMatch],
    retriever: FakeRetriever,
    facts: ExtractedFacts | None = None,
) -> list[tuple[str, str]]:
    """Retrieve and return (chunk id, origin) pairs."""
    ids = {chunk_id for m in matches for chunk_id in m.check_chunks}
    by_id = {chunk_id: make_chunk(chunk_id) for chunk_id in ids | {DEFAULT_CHUNK_ID}}
    result = retrieve(DESCRIPTION, facts or make_facts(), matches, by_id, retriever)
    return [(item.chunk.chunk_id, item.origin.value) for item in result.chunks]


def numbered(prefix: str, count: int) -> list[str]:
    return [f"{prefix}-{number}" for number in range(count)]


def test_order_is_triggered_then_possible_then_search() -> None:
    retriever = FakeRetriever({"phrase of": ["s1", "s2"]})

    found = run([possible("p1"), triggered("t1"), possible("p2"), triggered("t2")], retriever)

    assert found == [
        ("t1", "rule"),
        ("t2", "rule"),
        ("p1", "rule"),
        ("p2", "rule"),
        ("s1", "search"),
        ("s2", "search"),
    ]


def test_duplicates_are_removed_and_a_rule_chunk_stays_a_rule_chunk() -> None:
    retriever = FakeRetriever({"phrase of a": ["b", "s1"], "phrase of b": ["s1", "a", "s2"]})

    found = run([triggered("a", "c"), possible("b", "a")], retriever)

    assert found == [
        ("a", "rule"),
        ("c", "rule"),
        ("b", "rule"),
        ("s1", "search"),
        ("s2", "search"),
    ]


@pytest.mark.parametrize("rule_count", [MAX_CHUNKS, MAX_CHUNKS + 3])
def test_rule_chunks_are_never_cut_and_leave_no_place_for_search(rule_count: int) -> None:
    retriever = FakeRetriever({"phrase of": ["s1"]})

    found = run([triggered(*numbered("r", rule_count))], retriever)

    assert found == [(chunk_id, "rule") for chunk_id in numbered("r", rule_count)]


def test_search_fills_up_to_the_limit_even_if_its_best_hits_are_rule_chunks() -> None:
    rules = numbered("r", MAX_CHUNKS - 1)
    retriever = FakeRetriever({"phrase of": [*rules, "s1", "s2"]})

    found = run([triggered(*rules)], retriever)

    assert len(found) == MAX_CHUNKS
    assert found[-1] == ("s1", "search")


def test_raw_hits_keep_duplicates_and_rule_chunks() -> None:
    rules = numbered("r", MAX_CHUNKS)  # no place is left, but the search still runs
    retriever = FakeRetriever({"phrase of": ["r-0", "s1"]})
    by_id = {chunk_id: make_chunk(chunk_id) for chunk_id in rules}

    result = retrieve(
        DESCRIPTION, make_facts(), [triggered(*rules), possible("r-1")], by_id, retriever
    )

    assert [chunk.chunk_id for chunk in result.raw_hits] == ["r-0", "r-0", "s1", "s1"]
    assert [item.chunk.chunk_id for item in result.chunks] == rules


def test_every_matched_rule_gets_one_query_with_phrase_and_key_facts() -> None:
    retriever = FakeRetriever({})
    facts = make_facts(
        purpose=("ranks CVs", 0.9),
        users=("recruiters", 0.9),  # not part of the query
        affected_persons=("applicants", 0.0),  # used even without evidence
        data_types=("job histories", 0.9),
    )

    run([possible("p1", "p2"), triggered("t1", "t2")], retriever, facts)

    assert retriever.queries == [
        "phrase of t1 ranks CVs applicants job histories",
        "phrase of p1 ranks CVs applicants job histories",
    ]


def test_the_query_is_the_phrase_if_no_key_fact_is_known() -> None:
    retriever = FakeRetriever({})

    run([triggered("t1")], retriever)

    assert retriever.queries == ["phrase of t1"]


def test_rules_take_turns_so_that_one_rule_cannot_fill_all_places() -> None:
    retriever = FakeRetriever({"phrase of a": numbered("a-hit", 12), "phrase of b": ["b-hit"]})

    found = run([triggered("a"), triggered("b")], retriever)

    assert [chunk_id for chunk_id, _ in found[:5]] == ["a", "b", "a-hit-0", "b-hit", "a-hit-1"]
    assert len(found) == MAX_CHUNKS


def test_without_a_match_the_whole_description_is_searched() -> None:
    retriever = FakeRetriever({DESCRIPTION: numbered("s", 20)})

    found = run([], retriever, make_facts(purpose=("forecast", 0.9)))

    assert retriever.queries == [DESCRIPTION]
    hits = [(chunk_id, "search") for chunk_id in numbered("s", MAX_CHUNKS - 1)]
    assert found == [("art-95-1", "default"), *hits]


def test_the_default_chunk_follows_the_chunks_of_possible_rules() -> None:
    retriever = FakeRetriever({"phrase of": ["art-95-1", "s1"]})

    found = run([possible("p1")], retriever)

    assert found == [("p1", "rule"), ("art-95-1", "default"), ("s1", "search")]


def test_the_default_chunk_is_added_even_if_no_place_is_left() -> None:
    rules = numbered("p", MAX_CHUNKS)

    found = run([possible(*rules)], FakeRetriever({}))

    assert found == [*[(chunk_id, "rule") for chunk_id in rules], ("art-95-1", "default")]


def test_a_rule_chunk_stays_a_rule_chunk_even_if_it_is_the_default_chunk() -> None:
    found = run([possible("art-95-1")], FakeRetriever({}))

    assert found == [("art-95-1", "rule")]


def test_there_is_no_default_chunk_if_a_rule_is_triggered() -> None:
    found = run([possible("p1"), triggered("t1")], FakeRetriever({}))

    assert found == [("t1", "rule"), ("p1", "rule")]


def test_rule_chunks_are_grouped_by_criterion_with_shared_chunks_in_every_group() -> None:
    by_id = {chunk_id: make_chunk(chunk_id) for chunk_id in ["a", "b", "shared"]}
    matches = [possible("b", "shared"), triggered("a", "shared")]

    result = retrieve(DESCRIPTION, make_facts(), matches, by_id, FakeRetriever({}))

    groups = [(name, [c.chunk_id for c in group]) for name, group in result.rule_groups.items()]
    assert groups == [("rule-a", ["a", "shared"]), ("rule-b", ["b", "shared"])]


def test_a_rule_with_an_unknown_chunk_id_is_an_error() -> None:
    with pytest.raises(KeyError, match="missing"):
        retrieve(DESCRIPTION, make_facts(), [triggered("missing")], {}, FakeRetriever({}))
