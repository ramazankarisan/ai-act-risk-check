"""Tests for the content of data/rules/criteria_map.yaml."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from ai_act_check.adapters.bm25_retriever import tokenize
from ai_act_check.corpus import load_corpus
from ai_act_check.facts import Answer, Domain, ExtractedFacts
from ai_act_check.rules import Criterion
from ai_act_check.targeted_retrieval import DEFAULT_CHUNK_ID
from ai_act_check.verdicts import OTHER

MAP_PATH = Path(__file__).resolve().parents[1] / "data" / "rules" / "criteria_map.yaml"
CRITERIA = [
    Criterion.model_validate(row)
    for row in yaml.safe_load(MAP_PATH.read_text(encoding="utf-8"))["criteria"]
]
ANSWER_FIELDS = {
    "uses_biometrics",
    "infers_emotions",
    "in_workplace_or_education",
    "scores_social_behaviour",
    "influences_decisions",
    "targets_vulnerable_groups",
    "interacts_with_people",
    "generates_content",
}

# Per row: its conditions and the provisions it exists for. Catches a swapped or lost link,
# which the coverage tests below cannot see.
AT_WORK = {"infers_emotions": "true", "in_workplace_or_education": "true"}
WITH_BIOMETRICS = {"infers_emotions": "true", "uses_biometrics": "true"}
EXPECTED_ROWS: dict[str, tuple[dict[str, str], set[str]]] = {
    "emotions-at-work-or-education": (AT_WORK, {"art-5-1-f"}),
    "emotion-recognition": (WITH_BIOMETRICS, {"anx-III-1-c", "art-50-3"}),
    "social-scoring": ({"scores_social_behaviour": "true"}, {"art-5-1-c"}),
    "manipulation": ({"influences_decisions": "true"}, {"art-5-1-a"}),
    "vulnerable-groups": ({"targets_vulnerable_groups": "true"}, {"art-5-1-b"}),
    "interacts-with-people": ({"interacts_with_people": "true"}, {"art-50-1"}),
    "generates-content": (
        {"generates_content": "true"},
        {"art-50-2", "art-50-4", "art-5-1-ba", "art-5-1-bb"},
    ),
    "uses-biometrics": (
        {"uses_biometrics": "true"},
        {"art-5-1-e", "art-5-1-g", "anx-III-1-a", "anx-III-1-b", "art-50-3"},
    ),
    "area-biometrics": (
        {"domains": "biometrics"},
        {"anx-III-1-a", "anx-III-1-b", "art-5-1-e", "art-5-1-g", "art-5-1-h"},
    ),
    "area-critical-infrastructure": ({"domains": "critical_infrastructure"}, {"anx-III-2"}),
    "area-education": (
        {"domains": "education"},
        {"anx-III-3-a", "anx-III-3-b", "anx-III-3-c", "anx-III-3-d"},
    ),
    "area-employment": ({"domains": "employment"}, {"anx-III-4-a", "anx-III-4-b"}),
    "area-essential-services": (
        {"domains": "essential_services"},
        {"anx-III-5-a", "anx-III-5-b", "anx-III-5-c", "anx-III-5-d"},
    ),
    "area-law-enforcement": (
        {"domains": "law_enforcement"},
        {"anx-III-6-a", "anx-III-6-b", "anx-III-6-c", "anx-III-6-d", "anx-III-6-e"}
        | {"art-5-1-d", "art-5-1-h"},
    ),
    "area-migration": (
        {"domains": "migration"},
        {"anx-III-7-a", "anx-III-7-b", "anx-III-7-c", "anx-III-7-d"},
    ),
    "area-justice-and-democracy": (
        {"domains": "justice_and_democracy"},
        {"anx-III-8-a", "anx-III-8-b"},
    ),
}

each_criterion = pytest.mark.parametrize("criterion", CRITERIA, ids=lambda row: row.id)


@pytest.fixture(scope="module")
def corpus_texts() -> dict[str, str]:
    return {chunk.chunk_id: chunk.text for chunk in load_corpus()}


@pytest.fixture(scope="module")
def corpus_ids(corpus_texts: dict[str, str]) -> set[str]:
    return set(corpus_texts)


def test_ids_are_unique() -> None:
    ids = [row.id for row in CRITERIA]

    assert len(ids) == len(set(ids))


def test_every_row_is_in_the_expected_table() -> None:
    assert {row.id for row in CRITERIA} == set(EXPECTED_ROWS)


@each_criterion
def test_each_row_links_its_conditions_to_the_right_provisions(criterion: Criterion) -> None:
    conditions, provisions = EXPECTED_ROWS[criterion.id]

    assert criterion.when == conditions
    assert provisions <= set(criterion.check_chunks)


@each_criterion
def test_every_chunk_id_is_in_the_corpus(criterion: Criterion, corpus_ids: set[str]) -> None:
    assert set(criterion.check_chunks) <= corpus_ids
    assert len(criterion.check_chunks) == len(set(criterion.check_chunks))


@each_criterion
def test_conditions_use_existing_fields_and_values(criterion: Criterion) -> None:
    for field, value in criterion.when.items():
        assert field in ExtractedFacts.model_fields
        if field == "domains":
            assert Domain(value) is not Domain.UNKNOWN
        else:
            assert field in ANSWER_FIELDS  # free text such as `purpose` cannot be compared
            assert Answer(value) is not Answer.UNKNOWN


def test_every_annex_iii_area_has_a_row() -> None:
    areas = set(Domain) - {Domain.OTHER, Domain.UNKNOWN}

    assert {row.when["domains"] for row in CRITERIA if "domains" in row.when} == areas


def test_every_area_row_names_the_high_risk_rule_and_its_exceptions() -> None:
    for row in CRITERIA:
        if "domains" in row.when:
            assert {"art-6-2", "art-6-3"} <= set(row.check_chunks), row.id


def test_every_prohibition_and_annex_iii_point_is_in_a_row(corpus_ids: set[str]) -> None:
    # Points of Art. 5(1) end in letters: art-5-1-a, art-5-1-ba. "rest" is the closing text.
    prohibitions = {i for i in corpus_ids if i.startswith("art-5-1-")} - {"art-5-1-rest"}
    annex_iii = {i for i in corpus_ids if i.startswith("anx-III-")}
    listed = {chunk_id for row in CRITERIA for chunk_id in row.check_chunks}

    assert (len(prohibitions), len(annex_iii)) == (10, 25)  # guard: nothing lost in parsing
    assert prohibitions - listed == set()
    assert annex_iii - listed == set()


def test_emotion_rows_are_carried_by_the_emotion_fact() -> None:
    rows = [row for row in CRITERIA if "infers_emotions" in row.when]

    assert {row.main for row in rows} == {"infers_emotions"}


def test_main_must_be_one_of_the_conditions() -> None:
    raw = CRITERIA[0].model_dump() | {"main": "generates_content"}

    with pytest.raises(ValidationError, match="is not in 'when'"):
        Criterion.model_validate(raw)


def test_emotion_rows_name_the_legal_definition() -> None:
    rows = [row for row in CRITERIA if "infers_emotions" in row.when]

    assert rows
    assert all("art-3-pt-39" in row.check_chunks for row in rows)


@pytest.mark.parametrize("chunk_id", ["art-50-3", "anx-III-1-c"])
def test_emotion_recognition_duties_require_biometrics(chunk_id: str) -> None:
    rows = [row for row in CRITERIA if chunk_id in row.check_chunks]

    assert rows
    assert all(row.when.get("uses_biometrics") == "true" for row in rows)


def test_workplace_emotion_ban_does_not_require_biometrics() -> None:
    rows = [row for row in CRITERIA if "art-5-1-f" in row.check_chunks]

    assert rows
    assert all("uses_biometrics" not in row.when for row in rows)


def test_the_limits_of_the_content_prohibitions_are_read_with_them() -> None:
    # Art. 5(1a) says when (ba) and (bb) apply; Art. 5(1b) narrows (ba).
    rows = [row for row in CRITERIA if {"art-5-1-ba", "art-5-1-bb"} & set(row.check_chunks)]

    assert rows
    assert all({"art-5-1a", "art-5-1b"} <= set(row.check_chunks) for row in rows)


@each_criterion
def test_search_phrases_use_3_to_8_words_of_the_listed_provisions(
    criterion: Criterion, corpus_texts: dict[str, str]
) -> None:
    law = " ".join(corpus_texts[chunk_id] for chunk_id in criterion.check_chunks)

    assert 3 <= len(criterion.search_phrase.split()) <= 8
    assert set(tokenize(criterion.search_phrase)) <= set(tokenize(law))


def test_the_recital_on_high_risk_exceptions_is_read_with_them() -> None:
    rows = [row for row in CRITERIA if "art-6-3" in row.check_chunks]

    assert rows
    assert all("rec-53" in row.check_chunks for row in rows)


def test_the_default_chunk_is_in_the_corpus(corpus_ids: set[str]) -> None:
    assert DEFAULT_CHUNK_ID in corpus_ids


def test_no_row_uses_the_id_of_the_group_for_everything_else() -> None:
    assert OTHER not in {row.id for row in CRITERIA}
