"""Run the checks in evals/extraction_checks.yaml against the real model.

Not part of CI: it needs a model and costs money. The exit code is 1 if a check fails.
Usage (from the repo root, signed in with `az login`):

    uv run --env-file .env python -m scripts.check_extraction --runs 3
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict

from ai_act_check.extractor import LLMExtractor
from ai_act_check.facts import Answer, Fact
from ai_act_check.ports import Extractor
from evals.run_eval import PROVIDERS, make_llm

CHECKS_PATH = Path(__file__).resolve().parents[1] / "evals" / "extraction_checks.yaml"
DEFAULT_RUNS = 3  # the model's answers vary between runs


class ExtractionCheck(BaseModel):
    """One description, and whether one true/false/unknown field must be "true" for it."""

    model_config = ConfigDict(extra="forbid")  # a misspelled field name is an error

    id: str
    description: str
    field: str  # field of ExtractedFacts, e.g. "influences_decisions"
    is_true: bool  # False: the answer must not be "true"; "false" and "unknown" both pass


def load_checks(path: Path = CHECKS_PATH) -> list[ExtractionCheck]:
    """Load and validate the `checks:` list of a YAML file."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [ExtractionCheck.model_validate(raw) for raw in data["checks"]]


def run_check(check: ExtractionCheck, extractor: Extractor) -> bool:
    """Extract the facts once, print the answer and return whether the check passed.

    Only the value decides. The printed confidence is 0 if the evidence quote was invented.
    """
    fact: Fact[Answer] = getattr(extractor.extract(check.description), check.field)
    passed = (fact.value == Answer.TRUE) == check.is_true
    result = "ok  " if passed else "FAIL"
    answer = f'{fact.value} ({fact.confidence:.2f}) "{fact.evidence}"'
    print(f"{result} {check.id}: {check.field} = {answer}")
    return passed


def main(argv: Sequence[str] | None = None) -> None:
    """Run every check `--runs` times; exit with code 1 if one fails."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--provider", choices=PROVIDERS, default=PROVIDERS[0])
    parser.add_argument("--runs", type=int, default=DEFAULT_RUNS, help="times to run every check")
    args = parser.parse_args(argv)
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    checks = load_checks()
    llm, deployment = make_llm(args.provider)
    extractor = LLMExtractor(llm)
    print(f"{len(checks)} checks, {args.runs} runs on {args.provider} ({deployment})")
    results = [run_check(check, extractor) for check in checks for _ in range(args.runs)]
    print(f"{sum(results)} of {len(results)} passed")
    if not all(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
