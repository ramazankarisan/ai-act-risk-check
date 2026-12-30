"""Checks of the holdout set that do not show its content."""

from collections import Counter
from pathlib import Path

import pytest

from evals.schema import GOLDEN_DIR, GoldenCase, ReviewStatus, load_golden


def load_quietly(path: Path) -> list[GoldenCase]:
    """Load a golden file. If it is broken, fail with the error type only: the text shows cases."""
    try:
        return load_golden(path)
    except Exception as error:
        problem = type(error).__name__
    pytest.fail(f"{path.name} does not load: {problem}", pytrace=False)


@pytest.fixture(scope="module")
def holdout() -> list[GoldenCase]:
    return load_quietly(GOLDEN_DIR / "holdout.yaml")


def test_a_broken_file_fails_without_showing_its_content(tmp_path: Path) -> None:
    broken = tmp_path / "broken.yaml"
    broken.write_text("cases:\n  - id: 1\n    description: SECRET\n", encoding="utf-8")

    with pytest.raises(pytest.fail.Exception) as failure:
        load_quietly(broken)

    assert "SECRET" not in str(failure.value)
    assert failure.value.__context__ is None


def test_holdout_covers_every_class_and_is_reviewed(holdout: list[GoldenCase]) -> None:
    classes = Counter(case.expected_class.value for case in holdout)

    assert classes == {
        "prohibited": 1,
        "high_risk": 1,
        "transparency": 1,
        "minimal": 1,
        "unclear": 2,
    }
    assert all(case.review_status != ReviewStatus.DRAFT for case in holdout)


def test_only_the_unclear_cases_need_a_human(holdout: list[GoldenCase]) -> None:
    wrong = sum(case.should_flag != (case.expected_class.value == "unclear") for case in holdout)

    assert wrong == 0


def test_holdout_and_golden_set_have_no_case_in_common(holdout: list[GoldenCase]) -> None:
    golden = load_golden()
    shared_ids = {case.id for case in holdout} & {case.id for case in golden}
    shared_texts = {case.description for case in holdout} & {case.description for case in golden}

    assert (len(shared_ids), len(shared_texts)) == (0, 0)
