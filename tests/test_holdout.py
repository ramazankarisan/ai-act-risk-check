"""Checks of the holdout set that do not show its content."""

from collections import Counter

from evals.schema import GOLDEN_DIR, ReviewStatus, load_golden

HOLDOUT = load_golden(GOLDEN_DIR / "holdout.yaml")


def test_holdout_covers_every_class_and_is_reviewed() -> None:
    classes = Counter(case.expected_class.value for case in HOLDOUT)

    assert classes == {
        "prohibited": 1,
        "high_risk": 1,
        "transparency": 1,
        "minimal": 1,
        "unclear": 2,
    }
    assert all(case.review_status != ReviewStatus.DRAFT for case in HOLDOUT)


def test_only_the_unclear_cases_need_a_human() -> None:
    flagged = {case.id for case in HOLDOUT if case.should_flag}

    assert flagged == {case.id for case in HOLDOUT if case.expected_class.value == "unclear"}


def test_holdout_and_golden_set_have_no_case_in_common() -> None:
    golden = load_golden()
    shared_ids = {case.id for case in HOLDOUT} & {case.id for case in golden}
    shared_texts = {case.description for case in HOLDOUT} & {case.description for case in golden}

    assert (len(shared_ids), len(shared_texts)) == (0, 0)
