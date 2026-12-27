"""Tests for the eval runner: prediction mapping, statistics, pricing and the report."""

from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import pytest
from pydantic import BaseModel

from ai_act_check.baseline import BaselineAnswer
from ai_act_check.corpus import Chunk
from ai_act_check.ports import Usage
from ai_act_check.risk import RiskClass
from evals import run_eval
from evals.schema import GoldenCase, ReviewStatus


def make_chunk(chunk_id: str) -> Chunk:
    """Build a small hand-made chunk."""
    return Chunk(
        chunk_id=chunk_id,
        kind="article",
        text=f"text of {chunk_id}",
        source_url="https://example.test",
        source_version="test",
    )


class FakeRetriever:
    """Returns the same two chunks for every query."""

    def search(self, query: str, top_k: int = 8) -> list[Chunk]:
        return [make_chunk("art-5-1-f"), make_chunk("art-6-2")][:top_k]


class FakeLLM:
    """Answers depend on the use case text inside the user prompt."""

    def __init__(self, model: str = "gpt-test-2025") -> None:
        self.model = model

    def complete_json[T: BaseModel](
        self, system: str, user: str, schema: type[T]
    ) -> tuple[T, Usage]:
        if "emotion" in user:
            answer = BaselineAnswer(
                risk_class=RiskClass.PROHIBITED,
                cited_chunk_ids=["art-5-1-f"],
                needs_review=False,
                reasoning="Banned.",
            )
        else:
            answer = BaselineAnswer(
                risk_class=RiskClass.UNCLEAR,
                cited_chunk_ids=[],
                needs_review=True,
                reasoning="Not sure.",
            )
        usage = Usage(model=self.model, input_tokens=1000, output_tokens=200, latency_ms=50.0)
        return cast(T, answer), usage


class VaryingLLM:
    """Returns the given answers in order, one per call, so every run can differ."""

    def __init__(self, answers: list[BaselineAnswer]) -> None:
        self.answers = iter(answers)

    def complete_json[T: BaseModel](
        self, system: str, user: str, schema: type[T]
    ) -> tuple[T, Usage]:
        usage = Usage(model="gpt-test", input_tokens=1000, output_tokens=200, latency_ms=50.0)
        return cast(T, next(self.answers)), usage


def make_answer(
    risk_class: RiskClass, cited: list[str], needs_review: bool = False, reasoning: str = "Why."
) -> BaselineAnswer:
    """Build one LLM answer."""
    return BaselineAnswer(
        risk_class=risk_class,
        cited_chunk_ids=cited,
        needs_review=needs_review,
        reasoning=reasoning,
    )


def make_case(
    case_id: str,
    description: str,
    expected: RiskClass,
    articles: list[str],
    should_flag: bool,
) -> GoldenCase:
    """Build a golden case directly."""
    return GoldenCase(
        id=case_id,
        description=description,
        expected_class=expected,
        expected_articles=articles,
        should_flag=should_flag,
        source="synthetic",
        review_status=ReviewStatus.DRAFT,
        notes="",
    )


CASES = [
    make_case("c1", "Infer employee emotion at work", RiskClass.PROHIBITED, ["art-5-1-f"], False),
    make_case("c2", "Tool with vague purpose", RiskClass.HIGH_RISK, ["art-6-2"], True),
    make_case("c3", "Another emotion tool at school", RiskClass.PROHIBITED, ["art-5-1-f"], False),
]


def test_run_returns_one_run_per_case_in_order() -> None:
    runs = run_eval.run(CASES, FakeLLM(), FakeRetriever())

    assert [r.gold.id for r in runs] == ["c1", "c2", "c3"]


def test_run_maps_answer_to_prediction() -> None:
    runs = run_eval.run(CASES, FakeLLM(), FakeRetriever())

    first, second = runs[0].prediction, runs[1].prediction
    assert first.case_id == "c1"
    assert first.predicted_class == RiskClass.PROHIBITED
    assert first.cited_articles == ["art-5-1-f"]
    assert first.flagged is False
    assert second.predicted_class == RiskClass.UNCLEAR
    assert second.cited_articles == []
    assert second.flagged is True


def test_run_maps_retrieved_ids_to_prediction() -> None:
    runs = run_eval.run(CASES[:1], FakeLLM(), FakeRetriever())

    assert runs[0].prediction.retrieved_articles == ["art-5-1-f", "art-6-2"]


def test_run_stores_retrieved_ids_in_result() -> None:
    runs = run_eval.run(CASES[:1], FakeLLM(), FakeRetriever(), top_k=1)

    assert runs[0].result.retrieved_ids == ["art-5-1-f"]


@pytest.mark.parametrize(
    ("p", "expected"),
    [(50, 20.0), (95, 40.0), (100, 40.0), (1, 10.0), (0, 10.0)],
)
def test_percentile_uses_nearest_rank(p: float, expected: float) -> None:
    assert run_eval.percentile([40, 10, 30, 20], p) == expected


def test_percentile_of_single_value_is_that_value() -> None:
    assert run_eval.percentile([7.5], 95) == 7.5


def test_percentile_of_empty_list_raises_value_error() -> None:
    with pytest.raises(ValueError):
        run_eval.percentile([], 50)


def test_price_for_longest_prefix_wins(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(run_eval.PRICES_USD_PER_1M, "gpt-4", (1.0, 2.0))
    monkeypatch.setitem(run_eval.PRICES_USD_PER_1M, "gpt-4o-mini", (0.1, 0.2))

    assert run_eval.price_for("gpt-4o-mini-2024") == (0.1, 0.2)
    assert run_eval.price_for("gpt-4o") == (1.0, 2.0)


def test_price_for_unknown_model_is_none(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(run_eval.PRICES_USD_PER_1M, "gpt-4", (1.0, 2.0))

    assert run_eval.price_for("claude-x") is None


def test_estimate_cost_uses_input_and_output_prices(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(run_eval.PRICES_USD_PER_1M, "gpt-test", (2.0, 8.0))

    cost = run_eval.estimate_cost("gpt-test-2025", 1_000_000, 500_000)

    assert cost == pytest.approx(6.0)


def test_estimate_cost_unknown_model_is_none() -> None:
    assert run_eval.estimate_cost("no-such-model-zzz", 100, 100) is None


def test_build_report_contains_metrics_model_and_case_rows() -> None:
    runs = run_eval.run(CASES, FakeLLM(), FakeRetriever())

    report = run_eval.build_report(
        [runs], "foundry", "my-deployment", datetime(2026, 1, 2, tzinfo=UTC)
    )

    for name in run_eval.compute_metrics(runs):
        assert name in report
    assert "`gpt-test-2025`" in report
    assert "`my-deployment`" in report
    for case in CASES:
        assert f"| {case.id} |" in report


def test_build_report_contains_new_metrics_and_columns() -> None:
    runs = run_eval.run(CASES, FakeLLM(), FakeRetriever())

    report = run_eval.build_report([runs], "foundry", "d", datetime(2026, 1, 2, tzinfo=UTC))

    assert "silent miss rate" in report
    assert "retrieval recall@8" in report
    assert "| silent misses |" in report
    assert "| retrieval recall |" in report


def test_build_report_uses_tag_in_title() -> None:
    runs = run_eval.run(CASES, FakeLLM(), FakeRetriever())

    report = run_eval.build_report(
        [runs], "foundry", "d", datetime(2026, 1, 2, tzinfo=UTC), tag="v0b"
    )

    assert report.startswith("# Eval v0b")


def test_build_report_shows_na_cost_when_no_price(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(run_eval, "PRICES_USD_PER_1M", {})
    runs = run_eval.run(CASES, FakeLLM(), FakeRetriever())

    report = run_eval.build_report([runs], "foundry", "d", datetime(2026, 1, 2, tzinfo=UTC))

    assert "n/a (no price configured)" in report


def test_build_report_shows_cost_when_price_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(run_eval.PRICES_USD_PER_1M, "gpt-test", (1.0, 1.0))
    runs = run_eval.run(CASES, FakeLLM(), FakeRetriever())

    report = run_eval.build_report([runs], "foundry", "d", datetime(2026, 1, 2, tzinfo=UTC))

    # 3 cases x (1000 + 200) tokens at $1 per 1M tokens
    assert "$0.0036" in report


def test_make_llm_unknown_provider_raises_value_error() -> None:
    with pytest.raises(ValueError):
        run_eval.make_llm("x")


def test_build_report_without_runs_raises_value_error() -> None:
    with pytest.raises(ValueError):
        run_eval.build_report([], "foundry", "dep", datetime(2026, 11, 18, tzinfo=UTC))


def test_main_writes_report_for_provider(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """main wires golden set, LLM and retriever together and writes the report file."""
    from ai_act_check.adapters.bm25_retriever import BM25Retriever

    monkeypatch.setattr(run_eval, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(run_eval, "load_golden", lambda path: CASES)
    monkeypatch.setattr(run_eval, "make_llm", lambda provider: (FakeLLM(), "dep-x"))
    monkeypatch.setattr(BM25Retriever, "from_corpus", lambda: FakeRetriever())

    run_eval.main(["--provider", "foundry"])

    report = (tmp_path / "eval-v0-foundry.md").read_text()
    assert "# Eval v0: baseline on foundry" in report
    assert "`dep-x`" in report
    assert "| c1 |" in report


def test_main_tag_sets_report_title_and_file_name(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """--tag changes both the report title and the file name."""
    from ai_act_check.adapters.bm25_retriever import BM25Retriever

    monkeypatch.setattr(run_eval, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(run_eval, "load_golden", lambda path: CASES)
    monkeypatch.setattr(run_eval, "make_llm", lambda provider: (FakeLLM(), "dep-x"))
    monkeypatch.setattr(BM25Retriever, "from_corpus", lambda: FakeRetriever())

    run_eval.main(["--provider", "foundry", "--tag", "v0b"])

    report = (tmp_path / "eval-v0b-foundry.md").read_text()
    assert "# Eval v0b: baseline on foundry" in report
    assert not (tmp_path / "eval-v0-foundry.md").exists()


# --- Several runs -------------------------------------------------------------------------

TWO_CASES = CASES[:2]  # c1: prohibited, no flag; c2: high_risk, needs a flag


def varying_runs() -> list[list[run_eval.CaseRun]]:
    """Three runs over two cases: c1 is right, right, wrong; c2 is always right."""
    right_c1 = make_answer(RiskClass.PROHIBITED, ["art-5-1-f"])
    right_c2 = make_answer(RiskClass.HIGH_RISK, ["art-6-2"], needs_review=True)
    wrong_c1 = make_answer(RiskClass.MINIMAL, ["art-6-2"], reasoning="Third answer.")
    llm = VaryingLLM([right_c1, right_c2, right_c1, right_c2, wrong_c1, right_c2])
    return run_eval.run_many(TWO_CASES, llm, FakeRetriever(), n_runs=3)


def table_row(report: str, first_cell: str) -> list[str]:
    """Return the cells of the first table row that starts with the given cell."""
    row = next(line for line in report.splitlines() if line.startswith(f"| {first_cell} |"))
    return [cell.strip() for cell in row.strip("|").split("|")]


def varying_report() -> str:
    """Report for the three varying runs."""
    return run_eval.build_report(varying_runs(), "foundry", "d", datetime(2026, 1, 2, tzinfo=UTC))


def test_run_many_runs_every_case_in_every_run() -> None:
    all_runs = varying_runs()

    assert [[r.gold.id for r in runs] for runs in all_runs] == [["c1", "c2"]] * 3
    assert [runs[0].prediction.predicted_class for runs in all_runs] == [
        RiskClass.PROHIBITED,
        RiskClass.PROHIBITED,
        RiskClass.MINIMAL,
    ]


def test_run_many_rejects_zero_runs() -> None:
    with pytest.raises(ValueError, match="at least 1"):
        run_eval.run_many(TWO_CASES, FakeLLM(), FakeRetriever(), n_runs=0)


def test_report_shows_mean_worst_and_each_run_for_accuracy() -> None:
    cells = table_row(varying_report(), "class accuracy (definite cases)")

    assert cells[1:] == ["0.83", "0.50", "1.00", "1.00", "0.50"]


def test_report_worst_silent_miss_rate_is_the_highest() -> None:
    cells = table_row(varying_report(), "silent miss rate (lower is better)")

    assert cells[1:] == ["0.17", "0.50", "0.00", "0.00", "0.50"]


@pytest.mark.parametrize(
    ("metric", "values", "expected"),
    [
        ("citation recall", [0.4, 0.2, 0.3], 0.2),
        (run_eval.SILENT_MISS_RATE, [0.1, 0.3, 0.2], 0.3),
        (run_eval.REVIEW_RATE, [0.2, 0.7, 0.3], 0.7),
        (run_eval.REVIEW_RATE, [0.2, 0.0, 0.3], 0.0),
        (run_eval.REVIEW_RATE, [0.3, 0.1, 0.2], 0.1),
    ],
    ids=["lowest", "silent-miss-highest", "too-many-flags", "too-few-flags", "tie-is-lower"],
)
def test_worst_value_depends_on_the_metric(
    metric: str, values: list[float], expected: float
) -> None:
    assert run_eval.worst_value(metric, values, ideal_rate=0.2) == expected


def test_agreement_counts_the_most_common_class() -> None:
    c1_runs, c2_runs = zip(*varying_runs(), strict=True)

    assert run_eval.agreement(c1_runs) == 2
    assert run_eval.agreement(c2_runs) == 3


def test_agreement_is_one_when_every_run_differs() -> None:
    classes = [RiskClass.MINIMAL, RiskClass.UNCLEAR, RiskClass.HIGH_RISK]
    llm = VaryingLLM([make_answer(risk_class, []) for risk_class in classes])
    all_runs = run_eval.run_many(CASES[:1], llm, FakeRetriever(), n_runs=3)

    assert run_eval.agreement([runs[0] for runs in all_runs]) == 1


def test_report_shows_stability_per_case() -> None:
    report = varying_report()

    # predicted, agreed, correct, flagged, should flag, silent misses
    assert table_row(report, "c1")[2:8] == [
        "prohibited (2), minimal (1)",
        *("2/3", "2/3", "0/3", "no", "1/3"),
    ]
    assert table_row(report, "c2")[2:8] == [
        "high_risk (3)",
        *("3/3", "3/3", "3/3", "yes", "0/3"),
    ]
    assert "agreed on the risk class in 1 of 2 cases" in report


def test_report_shows_mean_citation_scores_per_case() -> None:
    # c1 cites the expected id in 2 of 3 runs; the retriever finds it every time.
    assert table_row(varying_report(), "c1")[8:] == ["0.67", "0.67", "1.00"]


def test_report_marks_a_wrong_but_stable_case() -> None:
    llm = VaryingLLM([make_answer(RiskClass.MINIMAL, [])] * 3)
    all_runs = run_eval.run_many(CASES[:1], llm, FakeRetriever(), n_runs=3)

    row = run_eval._stability_row([runs[0] for runs in all_runs]).split(" | ")

    assert row[3:5] == ["3/3", "0/3"]  # agreed, correct


def test_report_shows_the_answer_of_every_run() -> None:
    report = varying_report()

    assert report.count("- **Run 3:") == 2
    assert "- **Run 3: minimal**, cited art-6-2. Third answer. (50 ms, 1,200 tokens)" in report


def test_report_cost_covers_all_runs(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(run_eval.PRICES_USD_PER_1M, "gpt-test", (1.0, 1.0))

    report = varying_report()

    # 2 cases x 3 runs x 1,200 tokens at $1 per 1M tokens
    assert table_row(report, "estimated cost")[1] == "$0.0072"
    assert table_row(report, "estimated cost per run")[1] == "$0.0024"


@pytest.mark.parametrize(("extra_args", "n_runs"), [([], 3), (["--runs", "2"], 2)])
def test_main_runs_option(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, extra_args: list[str], n_runs: int
) -> None:
    from ai_act_check.adapters.bm25_retriever import BM25Retriever

    monkeypatch.setattr(run_eval, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(run_eval, "load_golden", lambda path: CASES)
    monkeypatch.setattr(run_eval, "make_llm", lambda provider: (FakeLLM(), "dep-x"))
    monkeypatch.setattr(BM25Retriever, "from_corpus", lambda: FakeRetriever())

    run_eval.main(["--provider", "foundry", *extra_args])

    assert f"- Runs: {n_runs}\n" in (tmp_path / "eval-v0-foundry.md").read_text()


def test_main_rejects_zero_runs() -> None:
    with pytest.raises(SystemExit):
        run_eval.main(["--provider", "foundry", "--runs", "0"])
