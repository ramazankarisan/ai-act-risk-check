"""Run a pipeline several times on every golden case and write a Markdown eval report.

LLM answers vary between runs, so one run is not enough to compare two versions. The report
shows the mean and the worst run of each metric, and how many runs agreed on each case.

Usage (from the repo root, signed in with `az login`):

    uv run --env-file .env python -m evals.run_eval --provider foundry --pipeline v1 --tag v1

Writes reports/eval-<tag>-<provider>.md (3 runs by default). Every case is also saved in
reports/raw/ as soon as it is done; `--resume` continues a stopped eval.
"""

import argparse
import hashlib
import math
import subprocess
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from statistics import fmean

from ai_act_check import baseline
from ai_act_check.corpus import CONSOLIDATED_CELEX_ID
from ai_act_check.judge import PROMPT_VERSION, SYSTEM_PROMPTS
from ai_act_check.ports import LLMClient
from ai_act_check.refusals import MODEL_REFUSED
from evals.metrics import (
    citation_precision,
    citation_recall,
    class_accuracy,
    flag_recall,
    retrieval_recall,
    review_rate,
    silent_miss_rate,
)
from evals.outcomes import (
    Classifier,
    Outcome,
    OutcomeStore,
    baseline_classifier,
    pipeline_classifier,
)
from evals.schema import GOLDEN_V0_PATH, GoldenCase, Prediction, load_golden

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"
PROVIDERS = ["foundry"]
# Pipeline name -> what the report calls it, and how it finds provisions.
PIPELINES = {
    "v0": ("baseline", "BM25 top 8"),
    "v1": ("pipeline v1", "matched rules, then BM25 up to 12"),
}
TOP_K = 8
DEFAULT_RUNS = 3

LATENCY_NOTE = (
    "It includes the pauses after rate limits and depends on the load, so it is only a rough"
    " guide and not a fair comparison between evals."
)

DEFAULT_NOTE = (
    "Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds"
    " it. Citation precision and citation recall include these. The row without them counts only"
    " what the judge cited."
)

# Metrics where a higher value is not better, so "worst run" needs its own rule.
SILENT_MISS_RATE = "silent miss rate (lower is better)"
REVIEW_RATE = "review rate"
RECALL_WITHOUT_DEFAULT = "citation recall without default citations"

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
    """One golden case with the outcome of one run."""

    gold: GoldenCase
    outcome: Outcome

    @property
    def prediction(self) -> Prediction:
        """What the metrics compare with the golden case."""
        return self.outcome.prediction


def run_many(
    cases: Sequence[GoldenCase],
    classifier: Classifier,
    n_runs: int,
    workers: int = 1,
    store: OutcomeStore | None = None,
) -> list[list[CaseRun]]:
    """Classify the whole golden set `n_runs` times; returns one list of case runs per run.

    With a `store`, cases that it already has are skipped and new ones are saved as soon as
    they are done. If a case fails, cases that have not started are cancelled.
    """
    if n_runs < 1:
        raise ValueError(f"n_runs must be at least 1, got {n_runs}")
    outcomes = dict(store.done) if store else {}
    jobs = [(number, gold) for number in range(1, n_runs + 1) for gold in cases]
    todo = [(number, gold) for number, gold in jobs if (number, gold.id) not in outcomes]
    with ThreadPoolExecutor(workers) as pool:
        futures = {pool.submit(classifier, gold): number for number, gold in todo}
        errors = []
        for future in as_completed(futures):
            if future.cancelled():
                continue
            if error := future.exception():
                errors.append(error)
                # Not pool.shutdown(cancel_futures=True): as_completed would wait forever.
                for waiting in futures:
                    waiting.cancel()
                continue
            number, outcome = futures[future], future.result()
            case_id = outcome.prediction.case_id
            print(f"  run {number}/{n_runs} {case_id}: {outcome.prediction.predicted_class}")
            outcomes[number, case_id] = outcome
            if store:
                store.add(number, outcome)
    if errors:
        raise errors[0]
    return [
        [CaseRun(gold, outcomes[number, gold.id]) for gold in cases]
        for number in range(1, n_runs + 1)
    ]


def compute_metrics(runs: Sequence[CaseRun]) -> dict[str, float]:
    """Score one run over the golden set with the eval metrics."""
    preds = [r.prediction for r in runs]
    golds = [r.gold for r in runs]
    judged = [
        pred.model_copy(
            update={
                "cited_articles": [
                    i for i in pred.cited_articles if i not in r.outcome.default_citations
                ]
            }
        )
        for r, pred in zip(runs, preds, strict=True)
    ]
    first_k = [
        pred.model_copy(update={"retrieved_articles": pred.retrieved_articles[:TOP_K]})
        for pred in preds
    ]
    return {
        SILENT_MISS_RATE: silent_miss_rate(preds, golds),
        "class accuracy (definite cases)": class_accuracy(preds, golds),
        "class accuracy (all cases)": class_accuracy(preds, golds, exclude_unclear=False),
        "citation precision": citation_precision(preds, golds),
        "citation recall": citation_recall(preds, golds),
        RECALL_WITHOUT_DEFAULT: citation_recall(judged, golds),
        "flag recall": flag_recall(preds, golds),
        REVIEW_RATE: review_rate(preds, golds),
        f"retrieval recall@{TOP_K}": retrieval_recall(first_k, golds),
        "retrieval recall (all chunks)": retrieval_recall(preds, golds),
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
    pipeline: str = "v0",
    prompt: str = baseline.PROMPT_VERSION,
) -> str:
    """Render the Markdown report: run info, metrics, stability, cost, and every answer."""
    if not all_runs or not all_runs[0]:
        raise ValueError("no case runs to report")
    # zip(*...) regroups the results: from one list per run to one tuple per case.
    by_case = list(zip(*all_runs, strict=True))
    sections = [
        _header(all_runs, provider, deployment, run_at, tag, pipeline, prompt),
        _metrics_section(all_runs),
        *([_checks_section(all_runs)] if pipeline == "v1" else []),
        _stability_section(by_case),
        _refusals_section(by_case),
        _cost_section(all_runs),
        _answers_section(by_case),
    ]
    return "\n\n".join(sections)


def _models(runs: Sequence[CaseRun]) -> list[str]:
    """The distinct model ids the provider reported, sorted."""
    return sorted({usage.model for r in runs for usage in r.outcome.usages})


def _flatten(all_runs: Sequence[Sequence[CaseRun]]) -> list[CaseRun]:
    """Put the case runs of all runs into one list."""
    return [r for runs in all_runs for r in runs]


def _header(
    all_runs: Sequence[Sequence[CaseRun]],
    provider: str,
    deployment: str,
    run_at: datetime,
    tag: str,
    pipeline: str,
    prompt: str,
) -> str:
    """Title and run information."""
    name, retrieval = PIPELINES[pipeline]
    models = ", ".join(f"`{m}`" for m in _models(_flatten(all_runs)))
    return "\n".join(
        [
            f"# Eval {tag}: {name} on {provider}",
            "",
            f"- Run at: {run_at:%Y-%m-%d %H:%M} UTC",
            f"- Deployment: `{deployment}`",
            f"- Model id: {models}",
            f"- Prompt version: `{prompt}`",
            f"- Corpus: `{CONSOLIDATED_CELEX_ID}`, recitals from the 2024 text",
            f"- Golden set: {len(all_runs[0])} cases, retrieval: {retrieval}",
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
        "",
        DEFAULT_NOTE,
    ]
    return "\n".join(lines)


def _checks_section(all_runs: Sequence[Sequence[CaseRun]]) -> str:
    """Per run: what the code corrected, and what the group `other` changed on its own."""
    per_run = [[r.outcome.stats for r in runs if r.outcome.stats] for runs in all_runs]
    rows = {
        "removed citations": [sum(s.removed_citations for s in run) for run in per_run],
        "missing verdicts": [sum(s.missing_verdicts for s in run) for run in per_run],
        "missing could_be values": [sum(s.missing_could_be for s in run) for run in per_run],
        "`other` alone changed the class": [
            sum(s.other_changed_class for s in run) for run in per_run
        ],
        "`other` alone caused a review": [
            sum(s.other_caused_review for s in run) for run in per_run
        ],
    }
    run_names = " | ".join(f"run {number}" for number in range(1, len(all_runs) + 1))
    lines = [
        "## Checks of the judge's answers",
        "",
        "Counts per run. The last two rows count cases: the verdicts are combined again without"
        " the group `other`, and the results are compared.",
        "",
        f"| check | total | {run_names} |",
        "|---" * (len(all_runs) + 2) + "|",
    ]
    for name, counts in rows.items():
        lines.append(f"| {name} | {sum(counts)} | " + " | ".join(map(str, counts)) + " |")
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


def total_refusals(runs: Sequence[CaseRun]) -> int | None:
    """Count the refused LLM calls. None if an old eval did not count them."""
    counts = [r.outcome.refusals for r in runs]
    known = [count for count in counts if count is not None]
    return sum(known) if len(known) == len(counts) else None


USAGE_NOTE = "Tokens and cost include refused calls only if the provider reported them."


def count_unanswered(runs: Sequence[CaseRun]) -> int:
    """Count the case runs without an answer, because the model refused twice."""
    return sum(r.outcome.reasoning == MODEL_REFUSED for r in runs)


def _refusals_section(by_case: Sequence[Sequence[CaseRun]]) -> str:
    """Per case: refused LLM calls, and the runs that got no answer because of them."""
    lines = ["## Refusals", ""]
    totals = [total_refusals(case_runs) for case_runs in by_case]
    if None in totals:
        return "\n".join([*lines, "Not counted in this eval."])
    if not any(totals):
        return "\n".join([*lines, "The model never refused a call."])
    lines += [
        "Calls that the model refused or a content filter blocked. Every refused call is asked once"
        " more. If that is refused too, the answer is unclear and flagged, and it counts like that"
        f" in all metrics. {USAGE_NOTE}",
        "",
        "| id | refused calls | runs with a refusal | runs without an answer |",
        "|---|---|---|---|",
    ]
    for case_runs, total in zip(by_case, totals, strict=True):
        if total:
            affected = sum(bool(r.outcome.refusals) for r in case_runs)
            unanswered = count_unanswered(case_runs)
            n_runs = len(case_runs)
            lines.append(
                f"| {case_runs[0].gold.id} | {total} | {affected}/{n_runs}"
                f" | {unanswered}/{n_runs} |"
            )
    return "\n".join(lines)


def case_cost(r: CaseRun) -> float:
    """Estimated USD cost of all LLM calls of one case; a model without a price counts as 0."""
    costs = [estimate_cost(u.model, u.input_tokens, u.output_tokens) for u in r.outcome.usages]
    return sum(cost or 0.0 for cost in costs)


def case_latency(r: CaseRun) -> float:
    """LLM time of one case in milliseconds: the calls run one after another."""
    return sum(usage.latency_ms for usage in r.outcome.usages)


def _cost_section(all_runs: Sequence[Sequence[CaseRun]]) -> str:
    """Token totals, estimated cost and latency percentiles over all runs."""
    runs = _flatten(all_runs)
    usages = [usage for r in runs for usage in r.outcome.usages]
    input_tokens = sum(usage.input_tokens for usage in usages)
    output_tokens = sum(usage.output_tokens for usage in usages)
    latencies = [case_latency(r) for r in runs]
    unpriced = [model for model in _models(runs) if price_for(model) is None]
    if unpriced:
        cost_text = per_run_text = f"n/a (no price configured for {', '.join(unpriced)})"
    else:
        # Priced per call, because the provider may report different model ids.
        cost = sum(case_cost(r) for r in runs)
        cost_text, per_run_text = f"${cost:.4f}", f"${cost / len(all_runs):.4f}"
    return "\n".join(
        [
            "## Cost and latency",
            "",
            f"Totals over all {len(all_runs)} runs ({len(usages)} LLM calls). Latency is the LLM"
            f" time per case. {LATENCY_NOTE}",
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
            pred = r.prediction
            tokens = sum(usage.input_tokens + usage.output_tokens for usage in r.outcome.usages)
            reasoning = " ".join(r.outcome.reasoning.split())  # keep it on one line
            flag = ", flagged" if pred.flagged else ""
            lines.append(
                f"- **Run {number}: {pred.predicted_class}{flag}**, cited"
                f" {_cited(r)}. {reasoning}"
                f" ({case_latency(r):,.0f} ms, {tokens:,} tokens)"
            )
        lines.append("")
    return "\n".join(lines).rstrip()


def _yes_no(value: bool) -> str:
    """Render a bool as yes or no."""
    return "yes" if value else "no"


def _ids(ids: Sequence[str]) -> str:
    """Render chunk ids as a comma-separated list, or a dash if empty."""
    return ", ".join(ids) if ids else "-"


def _cited(r: CaseRun) -> str:
    """Render the citations of one answer; the ones the code added are marked as default."""
    added = r.outcome.default_citations
    return _ids([f"{i} (default)" if i in added else i for i in r.prediction.cited_articles])


def make_llm(provider: str) -> tuple[LLMClient, str]:
    """Build the LLM adapter for a provider; returns the client and its deployment name."""
    if provider == "foundry":
        # Imported here so tests and other providers never load the Azure SDK.
        from ai_act_check.adapters.foundry_llm import FoundryLLMClient

        client = FoundryLLMClient.from_env()
        return client, client.deployment
    raise ValueError(f"unknown provider {provider!r}; choose from {PROVIDERS}")


def code_version() -> str:
    """Return the current commit, plus a hash of the uncommitted changes if there are any."""
    commit = _git("rev-parse", "--short=12", "HEAD").strip()
    changes = _git("diff", "HEAD", "--", ".", ":!reports")
    return f"{commit}-{_short_hash(changes)}" if changes else commit


def _git(*args: str) -> str:
    """Run a git command and return its output."""
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def _short_hash(text: str) -> str:
    """Return a short fingerprint of a text."""
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def main(argv: Sequence[str] | None = None) -> None:
    """Parse arguments, run the eval `--runs` times and write the report."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--provider", choices=PROVIDERS, required=True)
    parser.add_argument("--pipeline", choices=list(PIPELINES), default="v0")
    parser.add_argument("--prompt", choices=list(SYSTEM_PROMPTS), help="judge prompt of v1")
    parser.add_argument("--golden", type=Path, default=GOLDEN_V0_PATH)
    parser.add_argument("--runs", type=int, default=DEFAULT_RUNS, help="times to run every case")
    parser.add_argument("--workers", type=int, default=1, help="cases to run at the same time")
    parser.add_argument("--resume", action="store_true", help="continue a stopped eval")
    parser.add_argument("--tag", required=True, help="report name part, e.g. v0c")
    args = parser.parse_args(argv)
    if args.runs < 1 or args.workers < 1:
        parser.error("--runs and --workers must be at least 1")
    if args.prompt and args.pipeline != "v1":
        parser.error("--prompt needs --pipeline v1")
    prompt = baseline.PROMPT_VERSION if args.pipeline == "v0" else args.prompt or PROMPT_VERSION

    from ai_act_check.adapters.bm25_retriever import BM25Retriever

    cases = load_golden(args.golden)
    llm, deployment = make_llm(args.provider)
    name = f"{args.tag}-{args.provider}"
    setup = {
        "pipeline": args.pipeline,
        "prompt": prompt,
        "deployment": deployment,
        "code": code_version(),
        "golden": _short_hash("".join(case.model_dump_json() for case in cases)),
    }
    try:
        store = OutcomeStore(REPORTS_DIR / "raw" / f"{name}.jsonl", setup, args.resume)
    except ValueError as error:
        parser.error(str(error))

    retriever = BM25Retriever.from_corpus()
    if args.pipeline == "v0":
        classifier = baseline_classifier(llm, retriever)
    else:
        classifier = pipeline_classifier(llm, retriever, prompt)
    print(f"{len(cases)} cases x {args.runs} runs of {args.pipeline} on {name} ({deployment})")
    all_runs = run_many(cases, classifier, args.runs, args.workers, store)

    out = REPORTS_DIR / f"eval-{name}.md"
    report = build_report(
        all_runs, args.provider, deployment, datetime.now(UTC), args.tag, args.pipeline, prompt
    )
    out.write_text(report + "\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
