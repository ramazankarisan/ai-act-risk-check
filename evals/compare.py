"""Compare two saved evals and write one Markdown report.

Usage, after both evals have run:

    uv run python -m evals.compare v0c-10-foundry v1-foundry

Add --golden evals/golden/holdout.yaml for two evals of the holdout set.
Reads reports/raw/<name>.jsonl for both and writes reports/compare-<old>-<new>.md.
"""

import argparse
from collections.abc import Mapping, Sequence
from pathlib import Path
from statistics import fmean

from evals import run_eval
from evals.outcomes import read_outcomes, with_default_citations
from evals.run_eval import CaseRun, compute_metrics, ideal_review_rate, worst_value
from evals.schema import GOLDEN_V0_PATH, HOLDOUT_PATH, GoldenCase, load_golden


def load_runs(path: Path, cases: Sequence[GoldenCase]) -> list[list[CaseRun]]:
    """Read a saved eval as one list of case runs per run. Every run must be complete."""
    _setup, outcomes = read_outcomes(path)
    n_runs = max((run for run, _ in outcomes), default=0)
    jobs = [(run, case.id) for run in range(1, n_runs + 1) for case in cases]
    if not jobs or set(jobs) != set(outcomes):
        raise ValueError(f"{path} is not complete for these golden cases")
    return [
        [CaseRun(case, with_default_citations(outcomes[run, case.id])) for case in cases]
        for run in range(1, n_runs + 1)
    ]


def prompt_version(setup: Mapping[str, str]) -> str:
    """Return the prompt version of a saved eval.

    Files from before it was saved are from the last prompt of their pipeline at that time.
    """
    return setup.get("prompt") or {"v0": "v0c", "v1": "v1"}[setup["pipeline"]]


def best_value(metric: str, values: Sequence[float], ideal_rate: float) -> float:
    """Return the value of the best run, the counterpart of `worst_value`."""
    if metric == run_eval.SILENT_MISS_RATE:
        return min(values)
    if metric == run_eval.REVIEW_RATE:
        return min(values, key=lambda value: abs(value - ideal_rate))
    return max(values)


def build_report(
    old: Sequence[Sequence[CaseRun]],
    new: Sequence[Sequence[CaseRun]],
    names: tuple[str, str],
    prompts: tuple[str, str],
    held_out: bool = False,
) -> str:
    """Render the comparison: metrics, every case, cost, and why answers were wrong.

    `held_out` says that nobody tuned the pipeline on these cases.
    """
    return "\n\n".join(
        [
            _header(old, new, prompts, names, held_out),
            _metrics_section(old, new, names),
            _cases_section(old, new, names),
            _refusals_section(old, new, names),
            _cost_section(old, new, names),
            _wrong_answers_section(old, names[0]),
            _wrong_answers_section(new, names[1]),
        ]
    )


def _header(
    old: Sequence[Sequence[CaseRun]],
    new: Sequence[Sequence[CaseRun]],
    prompts: tuple[str, str],
    names: tuple[str, str],
    held_out: bool,
) -> str:
    """Title, size and how to read the report."""
    n_cases = len(old[0])
    if held_out:
        kind = (
            "- **Held-out result.** The rules and prompts were not adjusted on these cases.\n"
            f"- **Only {n_cases} cases**, so one case is about {100 / n_cases:.0f} percentage"
            " points of accuracy over all cases, and more in metrics over fewer cases. Small"
            " differences mean little."
        )
    else:
        kind = (
            "- **Not a held-out result.** The rules and prompts of the new pipeline were adjusted"
            " on these golden cases, so new cases can score lower."
        )
    return "\n".join(
        [
            f"# Comparison: {names[0]} and {names[1]}",
            "",
            f"- {'Holdout' if held_out else 'Golden'} set: {n_cases} cases",
            f"- Runs: {len(old)} and {len(new)}",
            f"- Prompt versions: `{prompts[0]}` and `{prompts[1]}`",
            f"- Refused calls: {_refusals(old)} and {_refusals(new)}. A case run without an answer"
            " counts as unclear and flagged in all metrics.",
            kind,
            "- Runs of the same case are not independent: more runs show how stable an answer is,"
            " not how well the pipeline works on other cases.",
        ]
    )


def _refusals(runs: Sequence[Sequence[CaseRun]]) -> str:
    """The refused calls of an eval and the case runs without an answer, or "not counted"."""
    flat = [r for run in runs for r in run]
    total = run_eval.total_refusals(flat)
    if total is None:
        return "not counted"
    return f"{total} ({run_eval.count_unanswered(flat)} case runs without an answer)"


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
    lines += ["", f"The ideal review rate is {ideal:.2f}.", "", run_eval.DEFAULT_NOTE]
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


def _refusals_section(
    old: Sequence[Sequence[CaseRun]], new: Sequence[Sequence[CaseRun]], names: tuple[str, str]
) -> str:
    """Per case: the refused calls and the runs without an answer."""
    rows = [
        f"| {old_case[0].gold.id} | {_refusals([old_case])} | {_refusals([new_case])} |"
        for old_case, new_case in zip(zip(*old, strict=True), zip(*new, strict=True), strict=True)
    ]
    return "\n".join(
        ["## Refused calls", "", f"| id | {names[0]} | {names[1]} |", "|---|---|---|", *rows]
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
        f"LLM time is the time of all calls of a case. {run_eval.LATENCY_NOTE}"
        f" {run_eval.USAGE_NOTE}",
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


def _wrong_answers_section(runs: Sequence[Sequence[CaseRun]], name: str) -> str:
    """Every answer with a wrong class, by case, with the judge's reasons."""
    lines = [f"## Wrong answers of {name}"]
    if not any(r.outcome.verdicts for run in runs for r in run):
        lines += ["", "Only the reasons behind the final class were saved for this eval."]
    n_header = len(lines)
    for case_runs in zip(*runs, strict=True):
        gold = case_runs[0].gold
        wrong = [
            _wrong_answer(number, r)
            for number, r in enumerate(case_runs, start=1)
            if r.prediction.predicted_class != gold.expected_class
        ]
        if wrong:
            lines += ["", f"### {gold.id}: expected {gold.expected_class}", "", *wrong]
    return "\n".join(lines if len(lines) > n_header else [*lines, "", "None."])


def _wrong_answer(number: int, r: CaseRun) -> str:
    """One wrong answer: every verdict with its reason, or the short reasoning of old files."""
    flag = "flagged" if r.prediction.flagged else "not flagged"
    head = f"- **Run {number}: {r.prediction.predicted_class}, {flag}**"
    if not r.outcome.verdicts:
        return f"{head}: {' '.join(r.outcome.reasoning.split())}"
    verdicts = [
        f"  - `{v.criterion_id}`: {v.risk_class}"
        + (f", could be {v.could_be}" if v.could_be else "")
        + f". {' '.join(v.reason.split())}"
        for v in r.outcome.verdicts
    ]
    return "\n".join([head, *verdicts])


def main(argv: Sequence[str] | None = None) -> None:
    """Read both evals and write the comparison."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("old", help="name of the first eval, e.g. v0c-10-foundry")
    parser.add_argument("new", help="name of the second eval, e.g. v1-foundry")
    parser.add_argument("--golden", type=Path, default=GOLDEN_V0_PATH, help="cases of both evals")
    args = parser.parse_args(argv)
    cases = load_golden(args.golden)
    paths = [run_eval.REPORTS_DIR / "raw" / f"{name}.jsonl" for name in (args.old, args.new)]
    old, new = [load_runs(path, cases) for path in paths]
    old_prompt, new_prompt = [prompt_version(read_outcomes(path)[0]) for path in paths]
    out = run_eval.REPORTS_DIR / f"compare-{args.old}-{args.new}.md"
    held_out = args.golden.resolve() == HOLDOUT_PATH.resolve()
    report = build_report(old, new, (args.old, args.new), (old_prompt, new_prompt), held_out)
    out.write_text(report + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
