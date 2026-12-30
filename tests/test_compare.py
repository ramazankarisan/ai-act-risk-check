"""Tests for the comparison of two saved evals."""

from pathlib import Path

import pytest
from test_run_eval import CASES, table_row

from ai_act_check.ports import Usage
from ai_act_check.risk import RiskClass
from evals import compare, run_eval
from evals.outcomes import Outcome, OutcomeStore
from evals.schema import Prediction

RIGHT = [case.expected_class for case in CASES]
MINIMAL = RiskClass.MINIMAL


def outcome(case_id: str, risk_class: RiskClass, calls: int, flagged: bool = False) -> Outcome:
    usage = Usage(model="gpt-test", input_tokens=900, output_tokens=100, latency_ms=2000)
    prediction = Prediction(case_id=case_id, predicted_class=risk_class, flagged=flagged)
    return Outcome(prediction=prediction, reasoning="Why.", usages=[usage] * calls)


def save(path: Path, runs: list[list[RiskClass]], calls: int = 1) -> None:
    """Save one outcome per class; every inner list is one run over the cases."""
    store = OutcomeStore(path, {"pipeline": "x"}, resume=False)
    for number, classes in enumerate(runs, start=1):
        for case, risk_class in zip(CASES, classes, strict=False):
            store.add(number, outcome(case.id, risk_class, calls))


def test_main_writes_the_comparison(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(run_eval, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(compare, "load_golden", lambda: CASES)
    save(tmp_path / "raw" / "old.jsonl", [[MINIMAL, *RIGHT[1:]], [MINIMAL, RIGHT[1], MINIMAL]])
    save(tmp_path / "raw" / "new.jsonl", [RIGHT, [RIGHT[0], MINIMAL, MINIMAL]], calls=2)

    compare.main(["old", "new"])

    report = (tmp_path / "compare-old-new.md").read_text()
    assert table_row(report, "class accuracy (definite cases)")[1:] == [
        "0.50 (0.33 to 0.67)",
        "0.67 (0.33 to 1.00)",
        "+0.17",
    ]
    assert table_row(report, "c1")[1:] == ["prohibited", "0/2", "2/2", "0/2", "0/2", "no"]
    assert table_row(report, "c2")[2:4] == ["2/2", "1/2"]
    assert table_row(report, "c3")[2:4] == ["1/2", "1/2"]
    assert "More often right with new: 1 cases, equally often: 1, less often: 1." in report
    assert table_row(report, "LLM calls")[1:] == ["1", "2"]
    assert table_row(report, "tokens")[1:] == ["1,000", "2,000"]
    assert table_row(report, "LLM time p50")[1:] == ["2.0 s", "4.0 s"]
    assert "Not a held-out result" in report


def test_an_incomplete_eval_is_refused(tmp_path: Path) -> None:
    save(tmp_path / "x.jsonl", [RIGHT, RIGHT[:2]])

    with pytest.raises(ValueError, match="not complete"):
        compare.load_runs(tmp_path / "x.jsonl", CASES)


@pytest.mark.parametrize(
    ("metric", "expected"),
    [("citation recall", 0.4), (run_eval.SILENT_MISS_RATE, 0.1), (run_eval.REVIEW_RATE, 0.2)],
)
def test_best_value_depends_on_the_metric(metric: str, expected: float) -> None:
    assert compare.best_value(metric, [0.4, 0.1, 0.2], ideal_rate=0.21) == expected
