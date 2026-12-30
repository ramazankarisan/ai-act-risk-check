"""Measure targeted retrieval on the golden set and compare it with the baseline search.

Per case and run: extract the facts with the LLM, match the rules, retrieve the chunks. The
judge is not involved. Only the extraction can differ between runs; rules and BM25 cannot.

Usage (from the repo root, signed in with `az login`):

    uv run --env-file .env python -m evals.run_retrieval --provider foundry --runs 3 --tag v1

Writes reports/retrieval-<tag>-<provider>.md.
"""

import argparse
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from statistics import fmean

import yaml

from ai_act_check.corpus import CONSOLIDATED_CELEX_ID, Chunk, load_corpus
from ai_act_check.extractor import LLMExtractor
from ai_act_check.ports import Extractor, Retriever
from ai_act_check.risk import RiskClass
from ai_act_check.rules import Criterion, CriterionMatch, match_criteria
from ai_act_check.targeted_retrieval import MAX_CHUNKS, ChunkOrigin, RetrievedChunk, retrieve
from evals.metrics import retrieval_recall
from evals.run_eval import DEFAULT_RUNS, PROVIDERS, REPORTS_DIR, TOP_K, make_llm
from evals.schema import GOLDEN_V0_PATH, GoldenCase, Prediction, load_golden

CRITERIA_PATH = Path(__file__).resolve().parent.parent / "data" / "rules" / "criteria_map.yaml"

RECALL_AT_K = f"recall@{TOP_K}"
RECALL_ALL = "recall over all chunks"
RECALL_RULES = "recall from rule chunks only"
RECALL_SEARCH = "search alone, all raw hits"
RECALL_SEARCH_AT_K = f"search alone, recall@{TOP_K}"
RECALL_SEARCH_AT_MAX = f"search alone, recall@{MAX_CHUNKS}"
AVERAGE_HITS = "average different search hits per case"
AVERAGE_CHUNKS = "average chunks per case"


@dataclass(frozen=True)
class RetrievalRun:
    """One golden case with the rules that matched and the chunks that were retrieved."""

    gold: GoldenCase
    matches: list[CriterionMatch]
    chunks: list[RetrievedChunk]
    raw_hit_ids: list[str]  # all search hits, before duplicates and rule chunks are removed

    @property
    def ids(self) -> list[str]:
        """All chunk ids, in order."""
        return [item.chunk.chunk_id for item in self.chunks]

    @property
    def rule_ids(self) -> list[str]:
        """Ids of the chunks that a matched rule names."""
        return [i.chunk.chunk_id for i in self.chunks if i.origin == ChunkOrigin.RULE]

    @property
    def hit_ids(self) -> list[str]:
        """The different search hits, best first, including those that are rule chunks."""
        return list(dict.fromkeys(self.raw_hit_ids))


def load_criteria(path: Path = CRITERIA_PATH) -> list[Criterion]:
    """Load and validate the criteria map."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [Criterion.model_validate(row) for row in data["criteria"]]


def run_case(
    gold: GoldenCase,
    extractor: Extractor,
    criteria: list[Criterion],
    chunks_by_id: Mapping[str, Chunk],
    retriever: Retriever,
) -> RetrievalRun:
    """Extract the facts of one case, match the rules and retrieve the chunks."""
    facts = extractor.extract(gold.description)
    matches = match_criteria(facts, criteria)
    result = retrieve(gold.description, facts, matches, chunks_by_id, retriever)
    raw_hit_ids = [chunk.chunk_id for chunk in result.raw_hits]
    return RetrievalRun(gold, matches, result.chunks, raw_hit_ids)


def recall(golds: Sequence[GoldenCase], ids_per_case: Sequence[Sequence[str]]) -> float:
    """Retrieval recall as in `evals.metrics`, for one list of chunk ids per case."""
    preds = [
        # There is no judge here, so class and flag are placeholders; the metric ignores them.
        Prediction(
            case_id=gold.id,
            predicted_class=RiskClass.UNCLEAR,
            flagged=False,
            retrieved_articles=list(ids),
        )
        for gold, ids in zip(golds, ids_per_case, strict=True)
    ]
    return retrieval_recall(preds, golds)


def compute_metrics(runs: Sequence[RetrievalRun]) -> dict[str, float]:
    """Score one run over the golden set."""
    golds = [r.gold for r in runs]
    return {
        RECALL_AT_K: recall(golds, [r.ids[:TOP_K] for r in runs]),
        RECALL_ALL: recall(golds, [r.ids for r in runs]),
        RECALL_RULES: recall(golds, [r.rule_ids for r in runs]),
        RECALL_SEARCH: recall(golds, [r.hit_ids for r in runs]),
        RECALL_SEARCH_AT_K: recall(golds, [r.hit_ids[:TOP_K] for r in runs]),
        RECALL_SEARCH_AT_MAX: recall(golds, [r.hit_ids[:MAX_CHUNKS] for r in runs]),
        AVERAGE_CHUNKS: fmean(len(r.chunks) for r in runs),
        AVERAGE_HITS: fmean(len(r.hit_ids) for r in runs),
    }


def baseline_ids(gold: GoldenCase, retriever: Retriever, top_k: int) -> list[str]:
    """What the baseline search returns: one query with the whole description."""
    return [chunk.chunk_id for chunk in retriever.search(gold.description, top_k=top_k)]


def baseline_metrics(golds: Sequence[GoldenCase], retriever: Retriever) -> dict[str, float]:
    """Recall of the baseline search, for its own 8 chunks and for as many as we allow here."""
    return {
        f"recall@{k}": recall(golds, [baseline_ids(gold, retriever, k) for gold in golds])
        for k in (TOP_K, MAX_CHUNKS)
    }


def build_report(
    all_runs: Sequence[Sequence[RetrievalRun]],
    baseline: Mapping[str, float],
    deployment: str,
    run_at: datetime,
    tag: str,
) -> str:
    """Render the Markdown report: run info, metrics, comparison, and every case."""
    if not all_runs or not all_runs[0]:
        raise ValueError("no runs to report")
    sections = [
        _header(all_runs, deployment, run_at, tag),
        _metrics_section(all_runs, baseline),
        _cases_section(all_runs),
        _missing_section(all_runs),
        _details_section(all_runs),
    ]
    return "\n\n".join(sections)


def _header(
    all_runs: Sequence[Sequence[RetrievalRun]], deployment: str, run_at: datetime, tag: str
) -> str:
    """Title and run information."""
    return "\n".join(
        [
            f"# Retrieval {tag}: rules first, then search",
            "",
            f"- Run at: {run_at:%Y-%m-%d %H:%M} UTC",
            f"- Fact extraction: `{deployment}`; no judge",
            f"- Corpus: `{CONSOLIDATED_CELEX_ID}`, recitals from the 2024 text",
            f"- Golden set: {len(all_runs[0])} cases, search: BM25, filled up to {MAX_CHUNKS}",
            f"- Runs: {len(all_runs)}",
        ]
    )


def _metrics_section(
    all_runs: Sequence[Sequence[RetrievalRun]], baseline: Mapping[str, float]
) -> str:
    """One row per metric, then the same recall for the baseline search."""
    per_run = [compute_metrics(runs) for runs in all_runs]
    run_names = " | ".join(f"run {number}" for number in range(1, len(all_runs) + 1))
    lines = [
        "## Metrics",
        "",
        f"| metric | mean | {run_names} |",
        "|---" * (len(all_runs) + 2) + "|",
    ]
    for name in per_run[0]:
        values = [metrics[name] for metrics in per_run]
        lines.append(
            f"| {name} | " + " | ".join(f"{v:.2f}" for v in [fmean(values), *values]) + " |"
        )
    lines += [
        "",
        "How to read these numbers:",
        "",
        "- **Not a held-out result.** The criteria map, the extractor prompt and the default chunk"
        " were adjusted on these golden cases. New cases can score lower.",
        "- **Recall does not count extra chunks as errors.** A wrong match lowers it only if it"
        f" pushes an expected chunk past the first {TOP_K}, or if it is triggered and so removes"
        " the default chunk.",
        f"- **Search alone** is what the queries returned: {MAX_CHUNKS} hits per query, one query"
        " per matched rule, or the whole description if no rule matched. It includes chunks that"
        f" a rule had already added. Several queries return more than {MAX_CHUNKS} hits, so"
        f" compare the @{TOP_K} and @{MAX_CHUNKS} rows with the baseline below.",
        "- Search alone still depends on the rules: they choose the search phrases, which use the"
        " wording of their own provisions.",
        "",
        "## Baseline search (as in eval-v0c)",
        "",
        "One BM25 query with the whole description. It has no LLM step, so every run is equal.",
        "",
        "| metric | value |",
        "|---|---|",
        *(f"| {name} | {value:.2f} |" for name, value in baseline.items()),
    ]
    return "\n".join(lines)


def _cases_section(all_runs: Sequence[Sequence[RetrievalRun]]) -> str:
    """Per-case table: means over the runs."""
    lines = [
        "## Per case",
        "",
        f"| id | {RECALL_AT_K} | all chunks | search alone (raw) | chunks |",
        "|---" * 5 + "|",
    ]
    for case_runs in zip(*all_runs, strict=True):
        means = [fmean(compute_metrics([r])[name] for r in case_runs) for name in _CASE_METRICS]
        cells = " | ".join(f"{value:.2f}" for value in means)
        lines.append(f"| {case_runs[0].gold.id} | {cells} |")
    return "\n".join(lines)


_CASE_METRICS = (RECALL_AT_K, RECALL_ALL, RECALL_SEARCH, AVERAGE_CHUNKS)


def _missing_section(all_runs: Sequence[Sequence[RetrievalRun]]) -> str:
    """List every case with an expected article that was not retrieved, or only after 8."""
    n_runs = len(all_runs)
    rows = []
    for case_runs in zip(*all_runs, strict=True):
        for chunk_id in case_runs[0].gold.expected_articles:
            missing = sum(chunk_id not in r.ids for r in case_runs)
            late = sum(chunk_id in r.ids[TOP_K:] for r in case_runs)
            if missing or late:
                case_id = case_runs[0].gold.id
                rows.append(f"| {case_id} | {chunk_id} | {missing}/{n_runs} | {late}/{n_runs} |")
    lines = ["## Missing expected articles", ""]
    if not rows:
        return "\n".join([*lines, f"None: every expected article is in the first {TOP_K} chunks."])
    lines += [
        f"| id | expected article | not retrieved (runs) | retrieved after the first {TOP_K} |",
        "|---" * 4 + "|",
    ]
    return "\n".join(lines + rows)


def _details_section(all_runs: Sequence[Sequence[RetrievalRun]]) -> str:
    """Matched rules and chunks of every case and run."""
    lines = ["## Details"]
    for case_runs in zip(*all_runs, strict=True):
        gold = case_runs[0].gold
        lines += ["", f"### {gold.id}", "", f"Expected: {', '.join(gold.expected_articles)}", ""]
        for number, r in enumerate(case_runs, start=1):
            rules = ", ".join(f"{m.criterion_id} ({m.status})" for m in r.matches) or "none"
            chunks = ", ".join(f"{i.chunk.chunk_id} ({i.origin})" for i in r.chunks)
            lines.append(f"- **Run {number}**, rules: {rules}. Chunks: {chunks}")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> None:
    """Run the retrieval `--runs` times on the golden set and write the report."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--provider", choices=PROVIDERS, required=True)
    parser.add_argument("--golden", type=Path, default=GOLDEN_V0_PATH)
    parser.add_argument("--runs", type=int, default=DEFAULT_RUNS, help="times to run every case")
    parser.add_argument("--tag", required=True, help="report name part, e.g. v1")
    args = parser.parse_args(argv)
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    from ai_act_check.adapters.bm25_retriever import BM25Retriever

    corpus = load_corpus()
    chunks_by_id = {chunk.chunk_id: chunk for chunk in corpus}
    retriever = BM25Retriever(corpus)
    criteria = load_criteria()
    golds = load_golden(args.golden)
    llm, deployment = make_llm(args.provider)
    extractor = LLMExtractor(llm)

    all_runs = []
    for number in range(1, args.runs + 1):
        print(f"Run {number}/{args.runs}", flush=True)
        all_runs.append([run_case(g, extractor, criteria, chunks_by_id, retriever) for g in golds])

    baseline = baseline_metrics(golds, retriever)
    report = build_report(all_runs, baseline, deployment, datetime.now(UTC), args.tag)
    REPORTS_DIR.mkdir(exist_ok=True)
    out = REPORTS_DIR / f"retrieval-{args.tag}-{args.provider}.md"
    out.write_text(report + "\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
