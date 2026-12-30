"""Write an eval report again from its saved outcomes, without any LLM call.

Use it after a change of the metrics or the report. The date of the runs stays the same.

    uv run python -m evals.rewrite_report v1-foundry
"""

import argparse
from collections.abc import Sequence
from datetime import UTC, datetime

from evals import run_eval
from evals.compare import load_runs, prompt_version
from evals.outcomes import read_outcomes
from evals.schema import load_golden

RUN_AT = "- Run at: "


def read_run_at(report: str) -> datetime:
    """Return when the eval ran, from the text of its current report."""
    line = next(line for line in report.splitlines() if line.startswith(RUN_AT))
    return datetime.strptime(line, f"{RUN_AT}%Y-%m-%d %H:%M UTC").replace(tzinfo=UTC)


def main(argv: Sequence[str] | None = None) -> None:
    """Read reports/raw/<name>.jsonl and write reports/eval-<name>.md again."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("name", help="<tag>-<provider>, e.g. v1-foundry")
    name = parser.parse_args(argv).name
    saved = run_eval.REPORTS_DIR / "raw" / f"{name}.jsonl"
    out = run_eval.REPORTS_DIR / f"eval-{name}.md"
    setup, _outcomes = read_outcomes(saved)
    tag, provider = name.rsplit("-", 1)
    report = run_eval.build_report(
        load_runs(saved, load_golden()),
        provider,
        setup["deployment"],
        read_run_at(out.read_text(encoding="utf-8")),
        tag,
        setup["pipeline"],
        prompt_version(setup),
    )
    note = "- Metrics: computed again later from the saved runs, without new LLM calls"
    report = report.replace("\n\n## Metrics", f"\n{note}\n\n## Metrics", 1)
    out.write_text(report + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
