"""Tests for the rewrite of EUR-Lex consolidated HTML into OJ markup."""

import pytest
from bs4 import BeautifulSoup

from ai_act_check.consolidated import consolidated_version, load_consolidated
from ai_act_check.corpus import Chunk, Source, parse_annexes, parse_articles

SOURCE = Source("u", "v")


def soup_of(body: str) -> BeautifulSoup:
    """Load a body snippet as a consolidated page."""
    page = f'<html><head><meta charset="utf-8"/></head><body>{body}</body></html>'
    return load_consolidated(page.encode())


def paragraph(label: str, text: str) -> str:
    """Build a consolidated numbered paragraph."""
    return (
        f'<div class="norm"><span class="no-parag">{label}  </span>'
        f'<div class="norm inline-element">{text}</div></div>'
    )


def point(label: str, text: str) -> str:
    """Build a consolidated lettered point."""
    return (
        '<div class="grid-container grid-list">'
        f'<div class="list grid-list-column-1"><span>{label} </span></div>'
        f'<div class="grid-list-column-2"><p class="norm">{text}</p></div></div>'
    )


def article_chunks(body: str) -> list[Chunk]:
    """Chunk a snippet as the body of Article 5."""
    html = (
        '<div class="eli-subdivision" id="art_5">'
        '<p class="title-article-norm">Article 5</p>'
        '<div class="eli-title" id="art_5.tit_1"><p>Title</p></div>'
        f"{body}</div>"
    )
    return parse_articles(soup_of(html), SOURCE)


def annex_chunks(numeral: str, body: str) -> list[Chunk]:
    """Chunk a snippet as the body of an annex."""
    html = (
        f'<div class="eli-container" id="anx_{numeral}">'
        f'<p class="title-annex-1">ANNEX {numeral}</p>'
        f'<p class="title-annex-2">Annex title</p>{body}</div>'
    )
    return parse_annexes(soup_of(html), SOURCE)


def test_lettered_paragraph_label_becomes_chunk_id() -> None:
    body = paragraph("1a.", "Inserted text.")

    chunks = article_chunks(body)

    assert [c.chunk_id for c in chunks] == ["art-5-1a"]
    assert chunks[0].paragraph == "1a"


def test_sibling_block_is_folded_into_preceding_paragraph() -> None:
    body = paragraph("1.", "First.") + '<p class="norm">Second subparagraph.</p>'

    chunks = article_chunks(body)

    assert [c.chunk_id for c in chunks] == ["art-5-1"]
    assert chunks[0].text == "1. First.\nSecond subparagraph."


def test_quoted_label_is_not_a_paragraph() -> None:
    body = paragraph("2.", "The following is added:") + paragraph("\u20183.", "Quoted text.")

    chunks = article_chunks(body)

    assert [c.chunk_id for c in chunks] == ["art-5-2"]
    assert "\u20183. Quoted text." in chunks[0].text


@pytest.mark.parametrize("marker", ["\u25bcM1", "\u2014\u2014\u2014\u2014\u2014"])
def test_amendment_marker_is_removed(marker: str) -> None:
    body = (
        paragraph("1.", "First.")
        + f'<p class="modref">{marker}</p>'
        + '<p class="norm">Second.</p>'
    )

    chunks = article_chunks(body)

    assert chunks[0].text == "1. First.\nSecond."


def test_footnote_ref_is_removed_with_its_brackets() -> None:
    footnote = '(<a href="#E0001"><span class="superscript">1</span></a>)'
    body = paragraph("1.", f"Directive {footnote}, as amended.")

    chunks = article_chunks(body)

    assert chunks[0].text == "1. Directive, as amended."


def test_superscript_becomes_exponent() -> None:
    body = paragraph("1.", 'More than 10<span class="superscript">25</span> operations.')

    chunks = article_chunks(body)

    assert chunks[0].text == "1. More than 10^25 operations."


def test_numbered_annex_div_owns_following_lettered_points() -> None:
    body = (
        '<p class="title-gr-seq-level-1">3. Quality management system</p>'
        '<div class="norm">3.1. The application shall include:</div>'
        + point("(a)", "the name;")
        + point("(b)", "the list.")
    )

    chunks = annex_chunks("VII", body)

    assert [c.chunk_id for c in chunks] == ["anx-VII-3-1-a", "anx-VII-3-1-b"]
    assert "3.1. The application shall include:" in chunks[0].text


def test_level_2_heading_and_code_table_become_one_chunk() -> None:
    body = (
        '<p class="title-gr-seq-level-2">a. AI systems subject to Annex I</p>'
        '<div class="centered"><table>'
        "<tr><td>AIP 0101</td><td>First code</td></tr>"
        "<tr><td>AIP 0102</td><td>Second code</td></tr>"
        "</table></div>"
    )

    chunks = annex_chunks("XIV", body)

    assert [c.chunk_id for c in chunks] == ["anx-XIV-a"]
    assert "a. AI systems subject to Annex I" in chunks[0].text
    assert "AIP 0101 First code" in chunks[0].text
    assert "AIP 0102 Second code" in chunks[0].text


def test_consolidated_version_reads_page_header() -> None:
    soup = soup_of('<p class="reference">02024R1689 \u2014 EN \u2014 27.07.2026 \u2014 001.001</p>')

    version = consolidated_version(soup)

    assert version == "Consolidated text 02024R1689-20260727"


def test_consolidated_version_without_header_raises() -> None:
    soup = soup_of('<p class="norm">No header here.</p>')

    with pytest.raises(ValueError, match="header not found"):
        consolidated_version(soup)
