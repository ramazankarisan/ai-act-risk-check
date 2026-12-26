"""Tests for the corpus parser: chunk ids, structure and text helpers."""

import json
import re
from collections import Counter
from pathlib import Path

import pytest
from bs4 import BeautifulSoup, Tag

from ai_act_check.corpus import (
    CONSOLIDATED_HTML_PATH,
    CONSOLIDATED_URL,
    RAW_HTML_PATH,
    SOURCE_URL,
    Chunk,
    label_key,
    load_corpus,
    load_document,
    parse_regulation,
    write_jsonl,
)
from ai_act_check.markup import clean_text, element_text

SOURCE_VERSION = "OJ L, 2024/1689, 12.7.2024"
CONSOLIDATED_VERSION = "Consolidated text 02024R1689-20260727"
INSERTED_ARTICLES = {"4a", "60a", "75a", "75b", "75c", "75d"}  # by Regulation (EU) 2026/1744


@pytest.fixture(scope="module")
def chunks() -> list[Chunk]:
    """Build the corpus in force (OJ recitals + consolidated text) once per module."""
    return load_corpus()


@pytest.fixture(scope="module")
def oj_chunks() -> list[Chunk]:
    """Parse the 2024 OJ version, the old side of the corpus diff."""
    return parse_regulation(RAW_HTML_PATH.read_bytes())


@pytest.fixture(scope="module")
def by_id(chunks: list[Chunk]) -> dict[str, Chunk]:
    """Index chunks by chunk_id."""
    return {chunk.chunk_id: chunk for chunk in chunks}


# --- Counts and uniqueness ----------------------------------------------------------------


def test_recital_count_is_180(chunks: list[Chunk]) -> None:
    recitals = {c.recital for c in chunks if c.kind == "recital"}

    assert len(recitals) == 180


def test_articles_are_1_to_113_plus_inserted(chunks: list[Chunk]) -> None:
    articles = {c.article for c in chunks if c.kind == "article"}

    assert articles == {str(number) for number in range(1, 114)} | INSERTED_ARTICLES


def test_oj_version_has_113_articles_and_13_annexes(oj_chunks: list[Chunk]) -> None:
    assert len({c.article for c in oj_chunks if c.kind == "article"}) == 113
    assert {c.annex for c in oj_chunks if c.kind == "annex"} == {
        *("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII")
    }


def test_oj_version_keeps_its_chunk_ids(oj_chunks: list[Chunk]) -> None:
    ids = [c.chunk_id for c in oj_chunks]
    points = {c.point for c in oj_chunks if c.article == "5" and c.paragraph == "1" and c.point}

    assert len(ids) == len(set(ids))
    assert points == set("abcdefgh")
    assert {"art-4", "art-43-1-sub2-a", "art-10-5-f", "anx-I-A-1", "anx-VII-3-1-a"} <= set(ids)


def test_annex_count_is_14(chunks: list[Chunk]) -> None:
    annexes = {c.annex for c in chunks if c.kind == "annex"}

    assert annexes == {
        "I",
        "II",
        "III",
        "IV",
        "V",
        "VI",
        "VII",
        "VIII",
        "IX",
        "X",
        "XI",
        "XII",
        "XIII",
        "XIV",
    }


def test_chunk_ids_are_unique(chunks: list[Chunk]) -> None:
    ids = [c.chunk_id for c in chunks]

    assert len(ids) == len(set(ids))


def test_no_chunk_has_empty_text(chunks: list[Chunk]) -> None:
    empty = [c.chunk_id for c in chunks if not c.text.strip()]

    assert empty == []


def test_article_50_is_present(chunks: list[Chunk]) -> None:
    assert any(c.article == "50" for c in chunks)


# --- Metadata -----------------------------------------------------------------------------


def test_source_version_is_oj_for_recitals_else_consolidated(chunks: list[Chunk]) -> None:
    versions = {(c.kind, c.source_version) for c in chunks}

    assert versions == {
        ("recital", SOURCE_VERSION),
        ("article", CONSOLIDATED_VERSION),
        ("annex", CONSOLIDATED_VERSION),
    }


def test_source_url_has_celex_base_and_anchor(chunks: list[Chunk]) -> None:
    base = {"recital": SOURCE_URL, "article": CONSOLIDATED_URL, "annex": CONSOLIDATED_URL}

    bad = [c.chunk_id for c in chunks if c.source_url != f"{base[c.kind]}#{_unit_key(c)}"]

    assert bad == []


def test_article_chunks_have_chapter(chunks: list[Chunk]) -> None:
    missing = [c.chunk_id for c in chunks if c.kind == "article" and not c.chapter]

    assert missing == []


def test_article_5_has_chapter_ii_and_title(chunks: list[Chunk]) -> None:
    art5 = [c for c in chunks if c.article == "5"]

    assert {c.chapter for c in art5} == {"II"}
    assert {c.title for c in art5} == {"Prohibited AI practices"}


# --- Article splitting --------------------------------------------------------------------


def test_art_5_1_points_are_a_to_h_plus_ba_bb(chunks: list[Chunk]) -> None:
    points = {c.point for c in chunks if c.article == "5" and c.paragraph == "1" and c.point}

    assert points == set("abcdefgh") | {"ba", "bb"}


def test_art_5_inserted_paragraphs_keep_their_letter(by_id: dict[str, Chunk]) -> None:
    assert by_id["art-5-1a"].paragraph == "1a"
    assert by_id["art-5-1b"].paragraph == "1b"


def test_art_5_1_has_rest_chunk_without_point(by_id: dict[str, Chunk]) -> None:
    rest = by_id["art-5-1-rest"]

    assert rest.point is None


def test_art_5_1_rest_starts_with_point_h_reference(by_id: dict[str, Chunk]) -> None:
    assert by_id["art-5-1-rest"].text.startswith("Point (h) of the first subparagraph")


def test_art_5_1_f_keeps_lead_in(by_id: dict[str, Chunk]) -> None:
    text = by_id["art-5-1-f"].text

    assert text.startswith("1. The following AI practices shall be prohibited:")
    assert "(f)" in text
    assert "emotions" in text


def test_art_43_1_repeated_runs_get_subparagraph_ids(by_id: dict[str, Chunk]) -> None:
    assert by_id["art-43-1-sub1-a"].subparagraph == 1
    assert by_id["art-43-1-sub2-a"].subparagraph == 2


def test_art_3_split_by_point_uses_pt(by_id: dict[str, Chunk]) -> None:
    assert "‘AI system’" in by_id["art-3-pt-1"].text


def test_short_unnumbered_article_is_one_chunk(chunks: list[Chunk]) -> None:
    assert [c.chunk_id for c in chunks if c.article == "87"] == ["art-87"]


def test_art_4_now_has_three_numbered_paragraphs(chunks: list[Chunk]) -> None:
    art4 = [c.chunk_id for c in chunks if c.article == "4"]

    assert art4 == ["art-4-1", "art-4-2", "art-4-3"]


def test_exponent_survives_in_art_51_2(by_id: dict[str, Chunk]) -> None:
    assert "10^25" in by_id["art-51-2"].text


# --- Recitals -----------------------------------------------------------------------------


def test_recital_text_has_no_printed_label(chunks: list[Chunk]) -> None:
    labelled = [c.chunk_id for c in chunks if c.kind == "recital" and re.match(r"\(\d+\)", c.text)]

    assert labelled == []


def test_footnote_marker_is_removed(by_id: dict[str, Chunk], oj_chunks: list[Chunk]) -> None:
    # Art. 78(1)(a) carries a footnote marker after "of the Council": "(57)" in the OJ HTML,
    # "(2)" in the consolidated HTML (superscript, so a leftover would read "(^2)").
    oj_text = next(c.text for c in oj_chunks if c.chunk_id == "art-78-1")
    text = by_id["art-78-1"].text

    assert "2016/943 of the European Parliament and of the Council;" in oj_text
    assert "(57)" not in oj_text
    assert "(57)" not in text
    assert "2016/943 of the European Parliament and of the Council;" in text


def test_no_footnote_or_amendment_marker_is_left(chunks: list[Chunk]) -> None:
    marked = [c.chunk_id for c in chunks if re.search(r"\(\^|\(\)|\*\d|[▼►◄]|——", c.text)]

    assert marked == []


# --- Annexes ------------------------------------------------------------------------------


def test_annex_iii_points_are_1_to_8(chunks: list[Chunk]) -> None:
    points = {c.point for c in chunks if c.annex == "III"}

    assert points == set("12345678")


def test_annex_iii_4_a_keeps_heading_lead_in(by_id: dict[str, Chunk]) -> None:
    text = by_id["anx-III-4-a"].text

    assert "4. Employment" in text
    assert "recruitment" in text


@pytest.mark.parametrize("chunk_id", ["anx-VIII-A-1", "anx-X-1-a", "anx-X-3"])
def test_annex_section_and_heading_ids_exist(by_id: dict[str, Chunk], chunk_id: str) -> None:
    assert chunk_id in by_id


def test_annex_ii_labels_are_synthetic(chunks: list[Chunk]) -> None:
    annex_ii = [c for c in chunks if c.annex == "II"]

    assert annex_ii
    assert all(c.synthetic_label for c in annex_ii)


def test_annex_iii_labels_are_not_synthetic(chunks: list[Chunk]) -> None:
    annex_iii = [c for c in chunks if c.annex == "III"]

    assert annex_iii
    assert not any(c.synthetic_label for c in annex_iii)


# --- No text lost -------------------------------------------------------------------------


def _words(text: str) -> Counter[str]:
    """Count lower-case words, ignoring punctuation and spacing differences."""
    return Counter(re.findall(r"\w+", text.lower()))


def _tokens(text: str) -> Counter[str]:
    """Count lower-case words and every single punctuation mark."""
    return Counter(re.findall(r"\w+|[^\w\s]", text.lower()))


def _unit_key(chunk: Chunk) -> str:
    """Return the OJ element id of the recital, article or annex a chunk belongs to."""
    if chunk.kind == "recital":
        return f"rct_{chunk.recital}"
    if chunk.kind == "article":
        return f"art_{chunk.article}"
    return f"anx_{chunk.annex}"


def _words_per_unit(chunks: list[Chunk]) -> dict[str, Counter[str]]:
    """Count the words of all chunks of each recital, article and annex."""
    chunk_words: dict[str, Counter[str]] = {}
    for chunk in chunks:
        chunk_words.setdefault(_unit_key(chunk), Counter()).update(_words(chunk.text))
    return chunk_words


def _source_tokens(unit: Tag) -> Counter[str]:
    """Count the tokens of a raw unit, without the empty "()" left by a removed footnote ref."""
    return _tokens(re.sub(r"\(\s*\)", "", element_text(unit)))


def test_every_consolidated_token_appears_in_its_units_chunks(chunks: list[Chunk]) -> None:
    # Reads the raw file, not the converted markup, so text lost in the conversion shows up.
    soup = BeautifulSoup(CONSOLIDATED_HTML_PATH.read_bytes(), "lxml")
    not_chunk_text = (
        '.modref, .title-article-norm, .eli-title, .title-annex-1, .title-annex-2, a[href^="#E0"]'
    )
    for element in soup.select(not_chunk_text):
        element.decompose()
    chunk_tokens: dict[str, Counter[str]] = {}
    for chunk in chunks:
        chunk_tokens.setdefault(_unit_key(chunk), Counter()).update(_tokens(chunk.text))

    units = soup.find_all("div", id=re.compile(r"^(art_\d+[a-z]*|anx_[IVXL]+)$"))
    lost = {
        str(unit["id"]): missing
        for unit in units
        if (missing := _source_tokens(unit) - chunk_tokens.get(str(unit["id"]), Counter()))
    }

    assert len(units) == 119 + 14
    assert lost == {}


def test_every_oj_word_appears_in_its_units_chunks(oj_chunks: list[Chunk]) -> None:
    # Lead-ins are repeated across point chunks, so chunks may have extra words, never fewer.
    soup = load_document(RAW_HTML_PATH.read_bytes())
    chunk_words = _words_per_unit(oj_chunks)
    text_classes = ["oj-normal", "oj-enumeration-spacing", "oj-ti-grseq-1"]

    lost: dict[str, Counter[str]] = {}
    for unit in soup.find_all("div", id=re.compile(r"^(rct_\d+|art_\d+|anx_[IVXL]+)$")):
        unit_id = str(unit["id"])
        source = Counter[str]()
        for block in unit.find_all(["p", "div"], class_=text_classes):
            inside_enumeration = block.find_parent(class_="oj-enumeration-spacing") is not None
            if not inside_enumeration:
                source.update(_words(element_text(block)))
        if unit_id.startswith("rct_"):
            source[unit_id.removeprefix("rct_")] -= 1  # printed "(27)" label is dropped on purpose
        missing = source - chunk_words.get(unit_id, Counter())
        if missing:
            lost[unit_id] = missing

    assert lost == {}


# --- Pure helpers -------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("label", "expected"),
    [("(a)", "a"), ("4.", "4"), ("3.1.", "3-1"), ("—", ""), ("", "")],
)
def test_label_key(label: str, expected: str) -> None:
    assert label_key(label) == expected


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("10 ^25 .", "10^25."),
        ("( OJ L 157 )", "(OJ L 157)"),
        ("a\xa0b", "a b"),
    ],
)
def test_clean_text(raw: str, expected: str) -> None:
    assert clean_text(raw) == expected


# --- JSONL --------------------------------------------------------------------------------


def test_write_jsonl_round_trip(tmp_path: Path) -> None:
    source = [
        Chunk(
            chunk_id="rec-1",
            kind="recital",
            recital=1,
            text="Äpfel and pears.",
            source_url=f"{SOURCE_URL}#rct_1",
            source_version=SOURCE_VERSION,
        ),
        Chunk(
            chunk_id="art-4",
            kind="article",
            article="4",
            text="AI literacy.",
            source_url=f"{SOURCE_URL}#art_4",
            source_version=SOURCE_VERSION,
        ),
    ]
    target = tmp_path / "out" / "chunks.jsonl"

    count = write_jsonl(source, target)

    lines = target.read_text(encoding="utf-8").splitlines()
    assert count == len(lines) == 2
    assert [Chunk.model_validate(json.loads(line)) for line in lines] == source
