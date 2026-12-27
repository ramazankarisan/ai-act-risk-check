"""Run the baseline several times on every golden case and write a Markdown eval report.

LLM answers vary between runs, so one run is not enough to compare two versions. The report
shows the mean and the worst run of each metric, and how many runs agreed on each case.

Usage (from the repo root, signed in with `az login`):

    uv run --env-file .env python -m evals.run_eval --provider foundry --runs 3 --tag v0c

Writes reports/eval-<tag>-<provider>.md (3 runs by default).
"""

import argparse
import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from statistics import fmean

from ai_act_check.baseline import BaselineResult, classify
from ai_act_check.corpus import CONSOLIDATED_CELEX_ID
from ai_act_check.ports import LLMClient, Retriever
from evals.metrics import (
    citation_precision,
    citation_recall,
    class_accuracy,
    flag_recall,
    retrieval_recall,
    review_rate,
    silent_miss_rate,
)
from evals.schema import GOLDEN_V0_PATH, GoldenCase, Prediction, load_golden

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
PROVIDERS = ["foundry"]
TOP_K = 8
DEFAULT_RUNS = 3

# Metrics where a higher value is not better, so "worst run" needs its own rule.
SILENT_MISS_RATE = "silent miss rate (lower is better)"
REVIEW_RATE = "review rate"

# Estimated list prices in USD per 1 million tokens: (input, output).
# Keys are model id prefixes, matched against the model id the provider reports.
# Azure Global Standard rates as of 2026-11-18; check the Azure OpenAI pricing page before
# relying on them. Reasoning tokens are billed as output tokens.
PRICES_USD_PER_1M: dict[str, tuple[float, float]] = {
    "gpt-5-mini": (0.25, 2.00),
    # Global Standard, short context, from the Azure Retail Prices API on 2026-12-27.
    "gpt-6-luna": (0.10, 0.50),
}


@dataclass(frozen=True)
class CaseRun:
    """One golden case, the baseline result for it, and the derived prediction."""

    gold: GoldenCase
    result: BaselineResult
    prediction: Prediction


def to_prediction(case_id: str, result: BaselineResult) -> Prediction:
    """Map the baseline answer onto the eval's prediction shape."""
    return Prediction(
        case_id=case_id,
        predicted_class=result.answer.risk_class,
        cited_articles=result.answer.cited_chunk_ids,
        flagged=result.answer.needs_review,
        retrieved_articles=result.retrieved_ids,
    )


def run(
    cases: Sequence[GoldenCase], llm: LLMClient, retriever: Retriever, top_k: int = TOP_K
) -> list[CaseRun]:
    """Classify every golden case with the baseline, one after another."""
    runs = []
    for gold in cases:
        print(f"  {gold.id} ...", flush=True)
        result = classify(gold.description, llm, retriever, top_k=top_k)
        runs.append(CaseRun(gold, result, to_prediction(gold.id, result)))
    return runs


def run_many(
    cases: Sequence[GoldenCase],
    llm: LLMClient,
    retriever: Retriever,
    n_runs: int,
    top_k: int = TOP_K,
) -> list[list[CaseRun]]:
    """Classify the whole golden set `n_runs` times; returns one list of case runs per run."""
    if n_runs < 1:
        raise ValueError(f"n_runs must be at least 1, got {n_runs}")
    all_runs = []
    for number in range(1, n_runs + 1):
        print(f"Run {number}/{n_runs}", flush=True)
        all_runs.append(run(cases, llm, retriever, top_k=top_k))
    return all_runs


def compute_metrics(runs: Sequence[CaseRun]) -> dict[str, float]:
    """Score one run over the golden set with the eval metrics."""
    preds = [r.prediction for r in runs]
    golds = [r.gold for r in runs]
    return {
        SILENT_MISS_RATE: silent_miss_rate(preds, golds),
        "class accuracy (definite cases)": class_accuracy(preds, golds),
        "class accuracy (all cases)": class_accuracy(preds, golds, exclude_unclear=False),
        "citation precision": citation_precision(preds, golds),
        "citation recall": citation_recall(preds, golds),
        "flag recall": flag_recall(preds, golds),
        REVIEW_RATE: review_rate(preds, golds),
        f"retrieval recall@{TOP_K}": retrieval_recall(preds, golds),
    }


def ideal_review_rate(runs: Sequence[CaseRun]) -> float:
    """Share of the golden cases that need human review."""
    return sum(r.gold.should_flag for r in runs) / len(runs)


def worst_value(metric: str, values: Sequence[float], ideal_rate: float) -> float:
    """Return the value of the worst run for a metric.

    Usually the lowest value. For the silent miss rate it is the highest, and for the review
    rate the one furthest from `ideal_rate`, because too many and too few flags are both bad.
    If two are equally far, the lower one is worse: a missing flag hides an error.
    """
    if metric == SILENT_MISS_RATE:
        return max(values)
    if metric == REVIEW_RATE:
        # Sort by distance (rounded, so float noise cannot decide a tie), then by low value.
        return max(values, key=lambda value: (round(abs(value - ideal_rate), 9), -value))
    return min(values)


def agreement(case_runs: Sequence[CaseRun]) -> int:
    """How many runs of one case gave its most common risk class (3 of 3 = fully stable)."""
    classes = Counter(r.prediction.predicted_class for r in case_runs)
    return max(classes.values())


def percentile(values: Sequence[float], p: float) -> float:
    """Nearest-rank percentile: the smallest value with at least p% of values at or below."""
    if not values:
        raise ValueError("no values")
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


def price_for(model: str) -> tuple[float, float] | None:
    """Return (input, output) USD per 1M tokens for the longest matching prefix, if any."""
    matches = [prefix for prefix in PRICES_USD_PER_1M if model.startswith(prefix)]
    if not matches:
        return None
    return PRICES_USD_PER_1M[max(matches, key=len)]


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Estimated USD cost, or None if the model has no price in the config."""
    price = price_for(model)
    if price is None:
        return None
    return (input_tokens * price[0] + output_tokens * price[1]) / 1_000_000


def build_report(
    all_runs: Sequence[Sequence[CaseRun]],
    provider: str,
    deployment: str,
    run_at: datetime,
    tag: str = "v0",
) -> str:
    """Render the Markdown report: run info, metrics, stability, cost, and every answer."""
    if not all_runs or not all_runs[0]:
        raise ValueError("no case runs to report")
    # zip(*...) regroups the results: from one list per run to one tuple per case.
    by_case = list(zip(*all_runs, strict=True))
    sections = [
        _header(all_runs, provider, deployment, run_at, tag),
        _metrics_section(all_runs),
        _stability_section(by_case),
        _cost_section(all_runs),
        _answers_section(by_case),
    ]
    return "\n\n".join(sections)


def _models(runs: Sequence[CaseRun]) -> list[str]:
    """The distinct model ids the provider reported, sorted."""
    return sorted({r.result.usage.model for r in runs})


def _flatten(all_runs: Sequence[Sequence[CaseRun]]) -> list[CaseRun]:
    """Put the case runs of all runs into one list."""
    return [r for runs in all_runs for r in runs]


def _header(
    all_runs: Sequence[Sequence[CaseRun]],
    provider: str,
    deployment: str,
    run_at: datetime,
    tag: str,
) -> str:
    """Title and run information."""
    models = ", ".join(f"`{m}`" for m in _models(_flatten(all_runs)))
    return "\n".join(
        [
            f"# Eval {tag}: baseline on {provider}",
            "",
            f"- Run at: {run_at:%Y-%m-%d %H:%M} UTC",
            f"- Deployment: `{deployment}`",
            f"- Model id: {models}",
            f"- Corpus: `{CONSOLIDATED_CELEX_ID}`, recitals from the 2024 text",
            f"- Golden set: {len(all_runs[0])} cases, retrieval: BM25 top {TOP_K}",
            f"- Runs: {len(all_runs)}",
        ]
    )


def _metrics_section(all_runs: Sequence[Sequence[CaseRun]]) -> str:
    """One row per metric: mean, worst run, and the value of each run."""
    ideal_rate = ideal_review_rate(all_runs[0])
    per_run = [compute_metrics(runs) for runs in all_runs]
    run_names = " | ".join(f"run {number}" for number in range(1, len(all_runs) + 1))
    lines = [
        "## Metrics",
        "",
        f"| metric | mean | worst run | {run_names} |",
        "|---" * (len(all_runs) + 3) + "|",
    ]
    for name in per_run[0]:
        values = [metrics[name] for metrics in per_run]
        cells = [fmean(values), worst_value(name, values, ideal_rate), *values]
        lines.append(f"| {name} | " + " | ".join(f"{value:.2f}" for value in cells) + " |")
    lines += [
        "",
        f"Review rate should be close to {ideal_rate:.2f} (share of cases that need review);"
        " read it together with flag recall. Its worst run is the one furthest from that value.",
    ]
    return "\n".join(lines)


def _stability_section(by_case: Sequence[Sequence[CaseRun]]) -> str:
    """Per-case table over all runs: how many runs agreed, and how many were right."""
    n_runs = len(by_case[0])
    stable = sum(agreement(case_runs) == n_runs for case_runs in by_case)
    lines = [
        "## Per-case stability",
        "",
        f"All {n_runs} runs agreed on the risk class in {stable} of {len(by_case)} cases."
        " Agreed: runs that gave the most common class. Stable does not mean correct.",
        "",
        "| id | expected | predicted (runs) | agreed | correct | flagged | should flag"
        " | silent misses | precision | recall | retrieval recall |",
        "|---" * 11 + "|",
    ]
    lines += [_stability_row(case_runs) for case_runs in by_case]
    lines += ["", "Precision, recall and retrieval recall are means over the runs."]
    return "\n".join(lines)


def _stability_row(case_runs: Sequence[CaseRun]) -> str:
    """One table row: a golden case over all runs."""
    n_runs = len(case_runs)
    gold = case_runs[0].gold
    preds = [r.prediction for r in case_runs]
    classes = Counter(pred.predicted_class for pred in preds)
    predicted = ", ".join(f"{name} ({count})" for name, count in classes.most_common())
    correct = sum(pred.predicted_class == gold.expected_class for pred in preds)
    flagged = sum(pred.flagged for pred in preds)
    silent = sum(silent_miss_rate([pred], [gold]) > 0 for pred in preds)
    precision = fmean(citation_precision([pred], [gold]) for pred in preds)
    recall = fmean(citation_recall([pred], [gold]) for pred in preds)
    retrieved = fmean(retrieval_recall([pred], [gold]) for pred in preds)
    return (
        f"| {gold.id} | {gold.expected_class} | {predicted} | {agreement(case_runs)}/{n_runs}"
        f" | {correct}/{n_runs} | {flagged}/{n_runs} | {_yes_no(gold.should_flag)}"
        f" | {silent}/{n_runs} | {precision:.2f} | {recall:.2f} | {retrieved:.2f} |"
    )


def _call_cost(r: CaseRun) -> float:
    """Estimated USD cost of one LLM call; 0.0 if its model has no price."""
    usage = r.result.usage
    return estimate_cost(usage.model, usage.input_tokens, usage.output_tokens) or 0.0


def _cost_section(all_runs: Sequence[Sequence[CaseRun]]) -> str:
    """Token totals, estimated cost and latency percentiles over all runs."""
    runs = _flatten(all_runs)
    input_tokens = sum(r.result.usage.input_tokens for r in runs)
    output_tokens = sum(r.result.usage.output_tokens for r in runs)
    latencies = [r.result.usage.latency_ms for r in runs]
    unpriced = [model for model in _models(runs) if price_for(model) is None]
    if unpriced:
        cost_text = per_run_text = f"n/a (no price configured for {', '.join(unpriced)})"
    else:
        # Priced per call, because the provider may report different model ids.
        cost = sum(_call_cost(r) for r in runs)
        cost_text, per_run_text = f"${cost:.4f}", f"${cost / len(all_runs):.4f}"
    return "\n".join(
        [
            "## Cost and latency",
            "",
            f"Totals over all {len(all_runs)} runs ({len(runs)} LLM calls).",
            "",
            "| item | value |",
            "|---|---|",
            f"| input tokens | {input_tokens:,} |",
            f"| output tokens | {output_tokens:,} |",
            f"| total tokens | {input_tokens + output_tokens:,} |",
            f"| estimated cost | {cost_text} |",
            f"| estimated cost per run | {per_run_text} |",
            f"| latency p50 | {percentile(latencies, 50):,.0f} ms |",
            f"| latency p95 | {percentile(latencies, 95):,.0f} ms |",
        ]
    )


def _answers_section(by_case: Sequence[Sequence[CaseRun]]) -> str:
    """Every answer: class, flag, cited ids and reasoning, grouped by case."""
    lines = ["## Answers", ""]
    for case_runs in by_case:
        gold = case_runs[0].gold
        lines += [f"### {gold.id}", ""]
        lines += [f"Expected: {gold.expected_class}, {_ids(gold.expected_articles)}", ""]
        for number, r in enumerate(case_runs, start=1):
            pred, usage = r.prediction, r.result.usage
            tokens = usage.input_tokens + usage.output_tokens
            reasoning = " ".join(r.result.answer.reasoning.split())  # keep it on one line
            flag = ", flagged" if pred.flagged else ""
            lines.append(
                f"- **Run {number}: {pred.predicted_class}{flag}**, cited"
                f" {_ids(pred.cited_articles)}. {reasoning}"
                f" ({usage.latency_ms:,.0f} ms, {tokens:,} tokens)"
            )
        lines.append("")
    return "\n".join(lines).rstrip()


def _yes_no(value: bool) -> str:
    """Render a bool as yes or no."""
    return "yes" if value else "no"


def _ids(ids: Sequence[str]) -> str:
    """Render chunk ids as a comma-separated list, or a dash if empty."""
    return ", ".join(ids) if ids else "-"


def make_llm(provider: str) -> tuple[LLMClient, str]:
    """Build the LLM adapter for a provider; returns the client and its deployment name."""
    if provider == "foundry":
        # Imported here so tests and other providers never load the Azure SDK.
        from ai_act_check.adapters.foundry_llm import FoundryLLMClient

        client = FoundryLLMClient.from_env()
        return client, client.deployment
    raise ValueError(f"unknown provider {provider!r}; choose from {PROVIDERS}")


def main(argv: Sequence[str] | None = None) -> None:
    """Parse arguments, run the eval `--runs` times and write the report."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--provider", choices=PROVIDERS, required=True)
    parser.add_argument("--golden", type=Path, default=GOLDEN_V0_PATH)
    parser.add_argument("--runs", type=int, default=DEFAULT_RUNS, help="times to run every case")
    parser.add_argument("--tag", required=True, help="report name part, e.g. v0c")
    args = parser.parse_args(argv)
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    from ai_act_check.adapters.bm25_retriever import BM25Retriever

    cases = load_golden(args.golden)
    llm, deployment = make_llm(args.provider)
    print(f"{len(cases)} cases x {args.runs} runs on {args.provider} ({deployment})")
    all_runs = run_many(cases, llm, BM25Retriever.from_corpus(), args.runs)

    REPORTS_DIR.mkdir(exist_ok=True)
    out = REPORTS_DIR / f"eval-{args.tag}-{args.provider}.md"
    report = build_report(all_runs, args.provider, deployment, datetime.now(UTC), args.tag)
    out.write_text(report + "\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
