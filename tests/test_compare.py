"""Tests for the comparison of two saved evals."""

from pathlib import Path

import pytest
from test_run_eval import CASES, table_row

from ai_act_check.ports import Usage
from ai_act_check.risk import RiskClass
from ai_act_check.verdicts import PossibleClass, Verdict, VerdictClass
from evals import compare, rewrite_report, run_eval
from evals.outcomes import Outcome, OutcomeStore, PipelineStats, with_default_citations
from evals.schema import HOLDOUT_PATH, Prediction

RIGHT = [case.expected_class for case in CASES]
MINIMAL = RiskClass.MINIMAL


def outcome(case_id: str, risk_class: RiskClass, calls: int, flagged: bool = False) -> Outcome:
    usage = Usage(model="gpt-test", input_tokens=900, output_tokens=100, latency_ms=2000)
    prediction = Prediction(case_id=case_id, predicted_class=risk_class, flagged=flagged)
    return Outcome(prediction=prediction, reasoning="Why.", usages=[usage] * calls)


STATS = PipelineStats(
    removed_citations=0,
    missing_verdicts=0,
    missing_could_be=0,
    other_changed_class=False,
    other_caused_review=False,
)


def save(path: Path, runs: list[list[RiskClass]], calls: int = 1) -> None:
    """Save one outcome per class; every inner list is one run over the cases."""
    setup = {"pipeline": "v1", "deployment": "dep", "prompt": f"prompt-{path.stem}"}
    store = OutcomeStore(path, setup, resume=False)
    for number, classes in enumerate(runs, start=1):
        for case, risk_class in zip(CASES, classes, strict=False):
            store.add(number, outcome(case.id, risk_class, calls))


def test_main_writes_the_comparison(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(run_eval, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(compare, "load_golden", lambda _path: CASES)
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
    assert "- Prompt versions: `prompt-old` and `prompt-new`" in report
    assert "## Wrong answers of new\n" in report
    assert "### c2: expected high_risk\n\n- **Run 2: minimal, not flagged**: Why." in report
    assert "### c1: expected prohibited\n\n- **Run 1: minimal, not flagged**: Why." in report


def test_the_holdout_report_says_how_little_six_cases_prove(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    paths = {HOLDOUT_PATH: CASES}
    monkeypatch.setattr(run_eval, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(compare, "load_golden", lambda path: paths[path])
    for name in ("old", "new"):
        save(tmp_path / "raw" / f"{name}.jsonl", [RIGHT])

    compare.main(["old", "new", "--golden", str(HOLDOUT_PATH)])

    report = (tmp_path / "compare-old-new.md").read_text()
    assert "- Holdout set: 3 cases" in report
    assert "**Held-out result.**" in report
    assert "**Only 3 cases**, so one case is about 33 percentage points" in report
    assert "Not a held-out result" not in report


def test_the_comparison_shows_refused_calls_per_case() -> None:
    refused = outcome("c1", RiskClass.UNCLEAR, calls=1, flagged=True)
    refused.refusals, refused.reasoning = 2, "model refused"
    old = [[run_eval.CaseRun(CASES[0], outcome("c1", MINIMAL, calls=1))]]
    new = [[run_eval.CaseRun(CASES[0], refused)]]

    section = compare._refusals_section(old, new, ("old", "new"))

    assert table_row(section, "c1") == [
        "c1",
        "not counted",
        "2 (1 case runs without an answer)",
    ]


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


def test_a_wrong_answer_shows_every_verdict_with_its_reason() -> None:
    wrong = outcome("c1", RiskClass.UNCLEAR, calls=2, flagged=True)
    wrong.verdicts = [
        Verdict(
            criterion_id="emotions",
            risk_class=VerdictClass.UNCLEAR,
            could_be=PossibleClass.PROHIBITED,
            citations=["art-5-1-f"],
            reason="Only a claim.",
        )
    ]

    lines = compare._wrong_answer(3, run_eval.CaseRun(CASES[0], wrong)).splitlines()

    assert lines == [
        "- **Run 3: unclear, flagged**",
        "  - `emotions`: unclear, could be prohibited. Only a claim.",
    ]


def test_a_report_is_written_again_with_its_old_date(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(run_eval, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(rewrite_report, "load_golden", lambda: CASES)
    save(tmp_path / "raw" / "v9-foundry.jsonl", [RIGHT])
    report = tmp_path / "eval-v9-foundry.md"
    report.write_text("# Old\n\n- Run at: 2026-01-02 03:04 UTC\n")

    rewrite_report.main(["v9-foundry"])

    text = report.read_text()
    assert "- Metrics: computed again later from the saved runs" in text
    assert text.startswith("# Eval v9: pipeline v1 on foundry\n\n- Run at: 2026-01-02 03:04 UTC\n")
    assert "- Prompt version: `prompt-v9-foundry`" in text


def test_a_saved_minimal_answer_of_v1_gets_the_default_citation() -> None:
    old = outcome("c1", MINIMAL, calls=2)
    old.stats = STATS
    gold = CASES[0].model_copy(
        update={"expected_class": MINIMAL, "expected_articles": ["art-95-1"], "should_flag": True}
    )

    new = with_default_citations(old)
    metrics = run_eval.compute_metrics([run_eval.CaseRun(gold, new)])

    assert new.prediction.cited_articles == new.default_citations == ["art-95-1"]
    assert old.prediction.cited_articles == []
    assert metrics["citation recall"] == 1.0
    assert metrics[run_eval.RECALL_WITHOUT_DEFAULT] == 0.0
    assert run_eval._cited(run_eval.CaseRun(gold, new)) == "art-95-1 (default)"


def test_the_baseline_gets_no_default_citation() -> None:
    old = outcome("c1", MINIMAL, calls=1)

    assert with_default_citations(old) == old


def test_loading_an_old_file_adds_the_default_citation(tmp_path: Path) -> None:
    store = OutcomeStore(tmp_path / "old.jsonl", {"pipeline": "v1"}, resume=False)
    store.add(1, outcome("c1", MINIMAL, calls=2).model_copy(update={"stats": STATS}))

    runs = compare.load_runs(store.path, CASES[:1])

    assert runs[0][0].prediction.cited_articles == ["art-95-1"]


@pytest.mark.parametrize(
    ("setup", "expected"),
    [
        ({"pipeline": "v0"}, "v0c"),
        ({"pipeline": "v1"}, "v1"),
        ({"pipeline": "v1", "prompt": "v1.1"}, "v1.1"),
    ],
)
def test_old_files_have_the_prompt_of_their_time(setup: dict[str, str], expected: str) -> None:
    assert compare.prompt_version(setup) == expected
