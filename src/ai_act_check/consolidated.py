"""Rewrite the EUR-Lex consolidated HTML into the Official Journal (OJ) markup.

EUR-Lex publishes the amended law as a "consolidated text" with different HTML from the OJ:
points are nested `div`s instead of tables, and paragraphs have no ids. `load_consolidated`
converts articles and annexes to the OJ shape, so `corpus` can chunk both versions with the
same code and the same chunk ids. The consolidated text contains no recitals.
"""

import re

from bs4 import BeautifulSoup, Tag
from bs4.element import NavigableString

from ai_act_check.markup import child_tags, clean_text, element_text, has_class

ARTICLE_ELEMENT_ID = re.compile(r"^art_\d+[a-z]*$")  # inserted articles: "art_4a"
ANNEX_ELEMENT_ID = re.compile(r"^anx_[IVXL]+$")

# A real paragraph label is "1." or "1a."; "‘8." belongs to text quoted from another act.
_PARAGRAPH_LABEL = re.compile(r"^(\d+[a-z]*)\.$")
_NUMBERED_TEXT = re.compile(r"^(\d+(?:\.\d+)*\.)\s+(.*)$", re.DOTALL)
_LAYOUT_CLASSES = ("modref", "separator-annex")  # amendment markers and ruler lines


def load_consolidated(html: bytes) -> BeautifulSoup:
    """Parse the consolidated HTML and convert its articles and annexes to OJ markup."""
    soup = BeautifulSoup(html, "lxml")
    _remove_footnote_refs(soup)
    for superscript in soup.select("span.superscript"):
        superscript.replace_with(f"^{superscript.get_text()}")
    for css_class in _LAYOUT_CLASSES:
        for element in soup.select(f".{css_class}"):
            element.decompose()
    soup.smooth()

    for article in soup.find_all("div", id=ARTICLE_ELEMENT_ID):
        _convert_article(soup, article)
    for annex in soup.find_all("div", id=ANNEX_ELEMENT_ID):
        _convert_annex(soup, annex)
    return soup


def consolidated_version(soup: BeautifulSoup) -> str:
    """Read the version from the page header, e.g. "Consolidated text 02024R1689-20260727"."""
    reference = soup.select_one("p.reference")
    match = re.match(
        r"(\w+) — EN — (\d\d)\.(\d\d)\.(\d{4})", element_text(reference) if reference else ""
    )
    if match is None:
        raise ValueError("consolidated text header not found")
    celex, day, month, year = match.groups()
    return f"Consolidated text {celex}-{year}{month}{day}"


def _remove_footnote_refs(soup: BeautifulSoup) -> None:
    """Remove footnote markers such as "(1)", including the brackets printed around them."""
    for ref in soup.select('a[href^="#E0"]'):
        before, after = ref.previous_sibling, ref.next_sibling
        if isinstance(before, NavigableString) and isinstance(after, NavigableString):
            before.replace_with(re.sub(r"\s*\(\s*$", "", before))
            after.replace_with(re.sub(r"^\s*\)", "", after))
        ref.decompose()


# --- Building OJ blocks -------------------------------------------------------------------


def _text_block(soup: BeautifulSoup, text: str, css_class: str = "oj-normal") -> Tag:
    """Create `<p class="oj-...">text</p>`."""
    block = soup.new_tag("p", attrs={"class": css_class})
    block.string = text
    return block


def _point_block(soup: BeautifulSoup, label: str, content: list[Tag]) -> Tag:
    """Create an OJ point: a one-row table with a label cell and a content cell."""
    table, row = soup.new_tag("table"), soup.new_tag("tr")
    label_cell, content_cell = soup.new_tag("td"), soup.new_tag("td")
    label_cell.append(_text_block(soup, label))
    content_cell.extend(content)
    row.extend([label_cell, content_cell])
    table.append(row)
    return table


def _is_point(element: Tag) -> bool:
    """True for a consolidated point: a grid with a label column and a content column."""
    return has_class(element, "grid-list")


def _is_paragraph(element: Tag) -> bool:
    """True for a `div` that prints a paragraph number next to its text."""
    return (
        element.name == "div"
        and element.find("span", class_="no-parag", recursive=False) is not None
    )


def _paragraph_parts(element: Tag) -> tuple[str, Tag]:
    """Return (printed label, content element) of a consolidated paragraph."""
    label, content = child_tags(element)
    return element_text(label), content


def _oj_blocks(soup: BeautifulSoup, element: Tag) -> list[Tag]:
    """Convert the content of an element into OJ blocks: text paragraphs and point tables.

    Text and inline tags between the blocks are kept as text blocks of their own.
    """
    blocks: list[Tag] = []
    loose: list[str] = []

    def flush() -> None:
        text = clean_text(" ".join(loose))
        if text:
            blocks.append(_text_block(soup, text))
        loose.clear()

    for child in element.children:
        if isinstance(child, Tag) and child.name in {"p", "div"}:
            flush()
            blocks += _oj_block(soup, child)
        else:
            loose.append(child.get_text(" "))
    flush()
    return blocks


def _oj_block(soup: BeautifulSoup, element: Tag) -> list[Tag]:
    """Convert one consolidated block; empty layout blocks disappear."""
    if _is_point(element):
        label, content = child_tags(element)
        return [_point_block(soup, element_text(label), _oj_blocks(soup, content))]
    if _is_paragraph(element):
        label_text, content = _paragraph_parts(element)
        first, *rest = _oj_blocks(soup, content)
        return [_text_block(soup, f"{label_text} {element_text(first)}"), *rest]
    text = element_text(element)
    return [_text_block(soup, text)] if text else []


# --- Articles -----------------------------------------------------------------------------


def _convert_article(soup: BeautifulSoup, article: Tag) -> None:
    """Rebuild an article: numbered paragraphs get an OJ-style `<div id="005.001">`.

    Blocks after a paragraph (later subparagraphs) are siblings in the consolidated text;
    in the OJ they are inside the paragraph, so they are moved into it.
    """
    number = str(article["id"]).removeprefix("art_")
    paragraph: Tag | None = None
    for child in child_tags(article):
        child.extract()
        if has_class(child, "title-article-norm"):
            article.append(_text_block(soup, element_text(child), "oj-ti-art"))
            continue
        if has_class(child, "eli-title"):
            article.append(child)
            continue
        if _is_paragraph(child):
            match = _PARAGRAPH_LABEL.match(_paragraph_parts(child)[0])
            if match:
                paragraph = soup.new_tag("div", id=f"{number}.{match.group(1)}")
                paragraph["class"] = "oj-paragraph"
                article.append(paragraph)
        (paragraph if paragraph is not None else article).extend(_oj_block(soup, child))


# --- Annexes ------------------------------------------------------------------------------


def _convert_annex(soup: BeautifulSoup, annex: Tag) -> None:
    """Rebuild an annex: titles, headings and one point table per item.

    Three cases need more than a block-by-block conversion:
    - A numbered `div` ("3.1. The application shall include:") owns the lettered points and
      `p.list` texts that follow it, as in the OJ.
    - A second-level heading ("a. AI systems subject to Annex I") owns the code table below it.
    - The code tables of Annex XIV become plain text of their item.
    """
    owner: Tag | None = None  # content cell that collects the following blocks
    for child in child_tags(annex):
        child.extract()
        text = element_text(child)
        if not text:
            continue
        numbered = _NUMBERED_TEXT.match(text)
        if has_class(child, "title-annex-1") or has_class(child, "title-annex-2"):
            annex.append(_text_block(soup, text, "oj-doc-ti"))
        elif has_class(child, "title-gr-seq-level-1"):
            annex.append(_text_block(soup, text, "oj-ti-grseq-1"))
            owner = None
        elif has_class(child, "title-gr-seq-level-2"):
            label, title = text.split(" ", 1)
            owner = _append_item(soup, annex, label, title)
        elif has_class(child, "centered") and owner is not None:
            owner.extend(_code_table_lines(soup, child))
        elif child.name == "div" and not _is_point(child) and numbered:
            owner = _append_item(soup, annex, numbered.group(1), numbered.group(2))
        else:
            belongs_to_item = _is_point(child) or has_class(child, "list")
            if owner is None or not belongs_to_item:
                annex.extend(_oj_block(soup, child))
            else:
                owner.extend(_oj_block(soup, child))


def _append_item(soup: BeautifulSoup, annex: Tag, label: str, text: str) -> Tag:
    """Append a point table to the annex and return its content cell."""
    table = _point_block(soup, label, [_text_block(soup, text)])
    annex.append(table)
    return table.find_all("td")[1]


def _code_table_lines(soup: BeautifulSoup, element: Tag) -> list[Tag]:
    """Convert each row of a code table into a text block, e.g. "AIB 0203 Emotion ..."."""
    return [_text_block(soup, element_text(row)) for row in element.find_all("tr")]
