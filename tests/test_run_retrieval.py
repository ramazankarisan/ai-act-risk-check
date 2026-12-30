"""Tests for the retrieval report, with a fake LLM (no network)."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
from test_extractor import FakeLLM, answer_with, fact
from test_targeted_retrieval import make_chunk

from ai_act_check.adapters.bm25_retriever import BM25Retriever
from ai_act_check.corpus import load_corpus
from ai_act_check.risk import RiskClass
from ai_act_check.targeted_retrieval import MAX_CHUNKS, ChunkOrigin, RetrievedChunk
from evals import run_retrieval
from evals.run_retrieval import RetrievalRun
from evals.schema import GoldenCase, ReviewStatus, load_golden


def make_run(case_id: str, expected: list[str], rule: list[str], search: list[str]) -> RetrievalRun:
    """Build a run of one case from chunk ids."""
    gold = GoldenCase(
        id=case_id,
        description="Some text",
        expected_class=RiskClass.MINIMAL,
        expected_articles=expected,
        should_flag=False,
        source="test",
        review_status=ReviewStatus.DRAFT,
        notes="",
    )
    chunks = [RetrievedChunk(make_chunk(i), ChunkOrigin.RULE) for i in rule]
    chunks += [RetrievedChunk(make_chunk(i), ChunkOrigin.SEARCH) for i in search]
    return RetrievalRun(gold, [], chunks)


def test_metrics_separate_the_first_8_all_chunks_and_search_hits() -> None:
    rules = [f"r{number}" for number in range(8)]
    runs = [
        make_run("a", ["r0", "s1"], rules, ["s1"]),  # s1 is the ninth chunk
        make_run("b", ["r0"], ["r0"], ["s1", "s2"]),
    ]

    assert run_retrieval.compute_metrics(runs) == {
        "recall@8": 0.75,
        "recall over all chunks": 1.0,
        "recall from search hits only": 0.25,
        "average chunks per case": 6.0,
    }


def test_report_shows_mean_baseline_and_missed_chunks() -> None:
    found = make_run("a", ["x", "y"], ["x"], ["y"])
    missed = make_run("a", ["x", "y"], ["x"], [])

    report = run_retrieval.build_report(
        [[found], [missed]], {"recall@8": 0.32}, "dep", datetime(2026, 1, 1, tzinfo=UTC), "t"
    )

    assert "| recall over all chunks | 0.75 | 1.00 | 0.50 |" in report
    assert "| recall@8 | 0.32 |" in report
    assert "| a | 0.75 | 0.75 | 0.25 | 1.50 | y (1) |" in report
    assert "Chunks: x (rule), y (search)" in report


def test_report_needs_runs() -> None:
    with pytest.raises(ValueError, match="no runs"):
        run_retrieval.build_report([], {}, "dep", datetime(2026, 1, 1, tzinfo=UTC), "t")


def test_baseline_recall_is_the_one_of_eval_v0c() -> None:
    golds = load_golden()
    baseline = run_retrieval.baseline_metrics(golds, BM25Retriever(load_corpus()))

    assert round(baseline["recall@8"], 2) == 0.32  # see reports/eval-v0c-foundry.md


def test_main_writes_a_report_with_the_real_map_and_search(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    llm = FakeLLM(answer_with(interacts_with_people=fact("true")))
    monkeypatch.setattr(run_retrieval, "make_llm", lambda provider: (llm, "dep-x"))
    monkeypatch.setattr(run_retrieval, "REPORTS_DIR", tmp_path)

    run_retrieval.main(["--provider", "foundry", "--runs", "2", "--tag", "t"])

    report = (tmp_path / "retrieval-t-foundry.md").read_text()
    assert "- Runs: 2" in report
    assert f"filled up to {MAX_CHUNKS}" in report
    assert "### transparency-001" in report


def test_main_rejects_zero_runs() -> None:
    with pytest.raises(SystemExit):
        run_retrieval.main(["--provider", "foundry", "--runs", "0", "--tag", "t"])
