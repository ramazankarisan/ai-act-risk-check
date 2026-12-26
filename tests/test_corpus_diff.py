"""Tests for the corpus diff report script."""

import importlib
from collections.abc import Callable, Sequence

import pytest

from ai_act_check.corpus import Chunk
from evals.schema import GoldenCase, ReviewStatus, RiskClass

Chunks = dict[str, Chunk]

# A plain `from scripts.corpus_diff import ...` makes mypy see the file under two module names
# (`scripts/` has no `__init__.py`), so the module is loaded at runtime and typed here.
_script = importlib.import_module("scripts.corpus_diff")
by_id: Callable[[Sequence[Chunk]], Chunks] = _script.by_id
replacements: Callable[[str, Sequence[str]], list[str]] = _script.replacements
mark_changes: Callable[[str, str], tuple[str, str]] = _script.mark_changes
golden_impact: Callable[[Sequence[GoldenCase], Chunks, Chunks], list[str]] = _script.golden_impact
build_report: Callable[[Chunks, Chunks, Sequence[GoldenCase]], str] = _script.build_report


def chunk(chunk_id: str, text: str) -> Chunk:
    """Build a minimal article chunk."""
    return Chunk(chunk_id=chunk_id, kind="article", text=text, source_url="u", source_version="v")


def case(
    expected: list[str], source: str, acceptable: list[str] | None = None, case_id: str = "c1"
) -> GoldenCase:
    """Build a golden case that names the given chunk ids."""
    return GoldenCase(
        id=case_id,
        description="A use case.",
        expected_class=RiskClass.UNCLEAR,
        expected_articles=expected,
        acceptable_articles=acceptable or [],
        should_flag=True,
        source=source,
        review_status=ReviewStatus.DRAFT,
        notes="",
    )


def section(lines: list[str], start: str, end: str | None = None) -> list[str]:
    """Return the report lines between two headings."""
    begin = lines.index(start) + 1
    return lines[begin : lines.index(end) if end else len(lines)]


def test_replacements_returns_only_splits_of_the_removed_id() -> None:
    added = ["art-4-1", "art-4a", "art-4a-1", "art-40-1", "art-4-2"]

    result = replacements("art-4", added)

    assert result == ["art-4-1", "art-4-2"]


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("a b c", "a x c", ("a ~~b~~ c", "a **x** c")),
        ("a c", "a b c", ("a c", "a **b** c")),
        ("a b c", "a c", ("a ~~b~~ c", "a c")),
        ("a b c", "a b c", ("a b c", "a b c")),
    ],
    ids=["replace", "insert", "delete", "equal"],
)
def test_mark_changes_marks_only_differences(old: str, new: str, expected: tuple[str, str]) -> None:
    result = mark_changes(old, new)

    assert result == expected


def test_golden_impact_reports_removed_chunk_with_its_fields() -> None:
    old = by_id([chunk("art-4", "text")])

    rows = golden_impact([case(["art-4"], "art-4")], old, {})

    assert rows == ["| c1 | `art-4` | expected, source | removed |"]


def test_golden_impact_reports_changed_text() -> None:
    old = by_id([chunk("art-6-1", "before")])
    new = by_id([chunk("art-6-1", "after")])

    rows = golden_impact([case([], "guideline", acceptable=["art-6-1"])], old, new)

    assert rows == ["| c1 | `art-6-1` | acceptable | text changed |"]


def test_golden_impact_reports_new_chunk_id() -> None:
    new = by_id([chunk("art-4-1", "text")])

    rows = golden_impact([case(["art-4-1"], "guideline")], {}, new)

    assert rows == ["| c1 | `art-4-1` | expected | new chunk id |"]


def test_golden_impact_skips_unaffected_chunk() -> None:
    chunks = by_id([chunk("art-6-1", "same")])

    rows = golden_impact([case(["art-6-1"], "art-6-1")], chunks, chunks)

    assert rows == []


def test_golden_impact_does_not_match_prefix_of_a_source_id() -> None:
    old = by_id([chunk("art-5-1", "lead"), chunk("art-5-1-c", "point")])
    new = by_id([chunk("art-5-1-c", "point")])

    rows = golden_impact([case([], "art-5-1-c")], old, new)

    assert rows == []


def report_lines() -> list[str]:
    """Build a report with one removed, one changed, one identical and two added chunks."""
    old = by_id([chunk("art-4", "whole"), chunk("art-6-1", "before"), chunk("art-7", "same")])
    new = by_id(
        [
            chunk("art-4-1", "first\nline"),
            chunk("art-4-2", "second"),
            chunk("art-6-1", "after"),
            chunk("art-7", "same"),
        ]
    )
    return build_report(old, new, [case(["art-4"], "guideline")]).splitlines()


@pytest.mark.parametrize(
    "row",
    [
        "| old corpus | 3 |",
        "| new corpus | 4 |",
        "| added | 2 |",
        "| removed | 1 |",
        "| changed text | 1 |",
        "| identical | 1 |",
    ],
)
def test_build_report_summarises_counts(row: str) -> None:
    lines = report_lines()

    assert row in lines


def test_build_report_lists_affected_golden_cases() -> None:
    lines = report_lines()

    rows = section(lines, "## Golden cases affected (v0)", "## Removed")

    assert "| c1 | `art-4` | expected | removed |" in rows


def test_build_report_notes_split_of_removed_chunk() -> None:
    lines = report_lines()

    removed = section(lines, "## Removed", "## Changed")

    assert "### art-4" in removed
    assert "No longer a chunk id. Now split into `art-4-1`, `art-4-2`." in removed
    assert "> whole" in removed


def test_build_report_shows_old_and_new_text_of_changed_chunk() -> None:
    lines = report_lines()

    changed = section(lines, "## Changed", "## Added")

    assert [line for line in changed if line.startswith("### ")] == ["### art-6-1"]
    assert "**Old:** ~~before~~" in changed
    assert "**New:** **after**" in changed


def test_build_report_quotes_added_chunk_on_one_line() -> None:
    lines = report_lines()

    added = section(lines, "## Added")

    assert "### art-4-1" in added
    assert "> first line" in added


def test_build_report_says_none_without_golden_impact() -> None:
    chunks = by_id([chunk("art-7", "same")])

    lines = build_report(chunks, chunks, []).splitlines()

    assert "None." in section(lines, "## Golden cases affected (v0)", "## Removed")
