"""Compare two saved evals and write one Markdown report.

Usage, after both evals have run:

    uv run python -m evals.compare v0c-10-foundry v1-foundry

Reads reports/raw/<name>.jsonl for both and writes reports/compare-<old>-<new>.md.
"""

import argparse
from collections.abc import Sequence
from pathlib import Path
from statistics import fmean

from evals import run_eval
from evals.outcomes import read_outcomes
from evals.run_eval import CaseRun, compute_metrics, ideal_review_rate, worst_value
from evals.schema import GoldenCase, load_golden


def load_runs(path: Path, cases: Sequence[GoldenCase]) -> list[list[CaseRun]]:
    """Read a saved eval as one list of case runs per run. Every run must be complete."""
    _setup, outcomes = read_outcomes(path)
    n_runs = max((run for run, _ in outcomes), default=0)
    jobs = [(run, case.id) for run in range(1, n_runs + 1) for case in cases]
    if not jobs or set(jobs) != set(outcomes):
        raise ValueError(f"{path} is not complete for these golden cases")
    return [
        [CaseRun(case, outcomes[run, case.id]) for case in cases] for run in range(1, n_runs + 1)
    ]


def best_value(metric: str, values: Sequence[float], ideal_rate: float) -> float:
    """Return the value of the best run, the counterpart of `worst_value`."""
    if metric == run_eval.SILENT_MISS_RATE:
        return min(values)
    if metric == run_eval.REVIEW_RATE:
        return min(values, key=lambda value: abs(value - ideal_rate))
    return max(values)


def build_report(
    old: Sequence[Sequence[CaseRun]], new: Sequence[Sequence[CaseRun]], names: tuple[str, str]
) -> str:
    """Render the comparison: metrics, every case, and cost."""
    return "\n\n".join(
        [
            _header(old, new, names),
            _metrics_section(old, new, names),
            _cases_section(old, new, names),
            _cost_section(old, new, names),
        ]
    )


def _header(
    old: Sequence[Sequence[CaseRun]], new: Sequence[Sequence[CaseRun]], names: tuple[str, str]
) -> str:
    """Title, size and how to read the report."""
    return "\n".join(
        [
            f"# Comparison: {names[0]} and {names[1]}",
            "",
            f"- Golden set: {len(old[0])} cases",
            f"- Runs: {len(old)} and {len(new)}",
            "- **Not a held-out result.** The rules and prompts of the new pipeline were adjusted"
            " on these golden cases, so new cases can score lower.",
            "- Runs of the same case are not independent: more runs show how stable an answer is,"
            " not how well the pipeline works on other cases.",
        ]
    )


def _metrics_section(
    old: Sequence[Sequence[CaseRun]], new: Sequence[Sequence[CaseRun]], names: tuple[str, str]
) -> str:
    """Mean, worst and best run of every metric for both evals."""
    ideal = ideal_review_rate(old[0])
    old_runs, new_runs = [[compute_metrics(run) for run in runs] for runs in (old, new)]
    lines = [
        "## Metrics",
        "",
        "Mean over the runs, with the worst and the best run in brackets.",
        "",
        f"| metric | {names[0]} | {names[1]} | change of the mean |",
        "|---|---|---|---|",
    ]
    for metric in old_runs[0]:
        cells, means = [], []
        for runs in (old_runs, new_runs):
            values = [run[metric] for run in runs]
            worst, best = worst_value(metric, values, ideal), best_value(metric, values, ideal)
            means.append(fmean(values))
            cells.append(f"{fmean(values):.2f} ({worst:.2f} to {best:.2f})")
        lines.append(f"| {metric} | {cells[0]} | {cells[1]} | {means[1] - means[0]:+.2f} |")
    lines += ["", f"The ideal review rate is {ideal:.2f}."]
    return "\n".join(lines)


def _cases_section(
    old: Sequence[Sequence[CaseRun]], new: Sequence[Sequence[CaseRun]], names: tuple[str, str]
) -> str:
    """Per case: in how many runs the class was right, and in how many it was flagged."""
    better = same = worse = 0
    rows = []
    for old_case, new_case in zip(zip(*old, strict=True), zip(*new, strict=True), strict=True):
        gold = old_case[0].gold
        old_right, new_right = _correct(old_case), _correct(new_case)
        old_share, new_share = old_right / len(old_case), new_right / len(new_case)
        better += new_share > old_share
        same += new_share == old_share
        worse += new_share < old_share
        rows.append(
            f"| {gold.id} | {gold.expected_class} | {old_right}/{len(old_case)}"
            f" | {new_right}/{len(new_case)} | {_flagged(old_case)}/{len(old_case)}"
            f" | {_flagged(new_case)}/{len(new_case)} | {'yes' if gold.should_flag else 'no'} |"
        )
    return "\n".join(
        [
            "## Per case",
            "",
            f"More often right with {names[1]}: {better} cases, equally often: {same}, less"
            f" often: {worse}.",
            "",
            f"| id | expected | right, {names[0]} | right, {names[1]} | flagged, {names[0]}"
            f" | flagged, {names[1]} | should flag |",
            "|---" * 7 + "|",
            *rows,
        ]
    )


def _correct(case_runs: Sequence[CaseRun]) -> int:
    """In how many runs the class was the expected one."""
    return sum(r.prediction.predicted_class == r.gold.expected_class for r in case_runs)


def _flagged(case_runs: Sequence[CaseRun]) -> int:
    """In how many runs the case was sent to a human."""
    return sum(r.prediction.flagged for r in case_runs)


def _cost_section(
    old: Sequence[Sequence[CaseRun]], new: Sequence[Sequence[CaseRun]], names: tuple[str, str]
) -> str:
    """Cost, tokens and LLM time per case."""
    lines = [
        "## Cost and latency per case",
        "",
        f"LLM time is the time of all calls of a case. {run_eval.LATENCY_NOTE}",
        "",
        f"| item | {names[0]} | {names[1]} |",
        "|---|---|---|",
    ]
    flat = [[r for run in runs for r in run] for runs in (old, new)]
    calls = [fmean(len(r.outcome.usages) for r in runs) for runs in flat]
    tokens = [
        fmean(sum(u.input_tokens + u.output_tokens for u in r.outcome.usages) for r in runs)
        for runs in flat
    ]
    costs = [fmean(run_eval.case_cost(r) for r in runs) for runs in flat]
    latencies = [[run_eval.case_latency(r) / 1000 for r in runs] for runs in flat]
    p50, p95 = ([run_eval.percentile(times, p) for times in latencies] for p in (50, 95))
    lines += [
        f"| LLM calls | {calls[0]:.0f} | {calls[1]:.0f} |",
        f"| tokens | {tokens[0]:,.0f} | {tokens[1]:,.0f} |",
        f"| estimated cost | ${costs[0]:.4f} | ${costs[1]:.4f} |",
        f"| LLM time p50 | {p50[0]:.1f} s | {p50[1]:.1f} s |",
        f"| LLM time p95 | {p95[0]:.1f} s | {p95[1]:.1f} s |",
    ]
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> None:
    """Read both evals and write the comparison."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("old", help="name of the first eval, e.g. v0c-10-foundry")
    parser.add_argument("new", help="name of the second eval, e.g. v1-foundry")
    args = parser.parse_args(argv)
    cases = load_golden()
    old, new = [
        load_runs(run_eval.REPORTS_DIR / "raw" / f"{name}.jsonl", cases)
        for name in (args.old, args.new)
    ]
    out = run_eval.REPORTS_DIR / f"compare-{args.old}-{args.new}.md"
    out.write_text(build_report(old, new, (args.old, args.new)) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
