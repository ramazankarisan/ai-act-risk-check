"""Tests for the content of data/rules/criteria_map.yaml."""

from pathlib import Path

import pytest
import yaml

from ai_act_check.corpus import load_corpus
from ai_act_check.facts import Answer, Domain, ExtractedFacts
from ai_act_check.rules import Criterion

MAP_PATH = Path(__file__).resolve().parents[1] / "data" / "rules" / "criteria_map.yaml"
CRITERIA = [
    Criterion.model_validate(row)
    for row in yaml.safe_load(MAP_PATH.read_text(encoding="utf-8"))["criteria"]
]
ANSWER_FIELDS = {
    "uses_biometrics",
    "infers_emotions",
    "in_workplace_or_education",
    "interacts_with_people",
    "generates_content",
}

each_criterion = pytest.mark.parametrize("criterion", CRITERIA, ids=lambda row: row.id)


@pytest.fixture(scope="module")
def corpus_ids() -> set[str]:
    return {chunk.chunk_id for chunk in load_corpus()}


def test_ids_are_unique() -> None:
    ids = [row.id for row in CRITERIA]

    assert len(ids) == len(set(ids))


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


def test_every_annex_iii_chunk_is_in_a_row(corpus_ids: set[str]) -> None:
    annex_iii = {chunk_id for chunk_id in corpus_ids if chunk_id.startswith("anx-III-")}
    listed = {chunk_id for row in CRITERIA for chunk_id in row.check_chunks}

    assert annex_iii  # guard: the prefix still exists
    assert annex_iii <= listed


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
