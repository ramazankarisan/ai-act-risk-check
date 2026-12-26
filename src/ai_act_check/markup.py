"""Small text and HTML helpers shared by the corpus parsers."""

import re

from bs4 import Tag


def clean_text(text: str) -> str:
    """Normalise whitespace: no non-breaking spaces, single spaces, none before punctuation.

    Joining inline elements with spaces leaves gaps such as "10 ^25 ." or "( OJ L 157";
    the last two substitutions remove them.
    """
    text = re.sub(r"\s+", " ", text.replace("\xa0", " "))
    text = re.sub(r"\s+([.,;:)\]^])", r"\1", text)  # "10 ^25 ." -> "10^25."
    text = re.sub(r"([(\[])\s+", r"\1", text)  # "( OJ" -> "(OJ"
    return text.strip()


def element_text(element: Tag) -> str:
    """Return the cleaned visible text of an element, words separated by single spaces."""
    return clean_text(element.get_text(" "))


def child_tags(element: Tag) -> list[Tag]:
    """Return the direct child elements, skipping text nodes."""
    return [child for child in element.children if isinstance(child, Tag)]


def has_class(element: Tag, css_class: str) -> bool:
    """True if the element carries the given CSS class."""
    return css_class in (element.get("class") or [])
