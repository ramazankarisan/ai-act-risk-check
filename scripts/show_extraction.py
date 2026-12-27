"""Print the facts the LLM extracts from one golden case.

Usage (from the repo root, signed in with `az login`):

    uv run --env-file .env python -m scripts.show_extraction high_risk-001
"""

import argparse
from collections.abc import Sequence

from ai_act_check.extractor import LLMExtractor
from ai_act_check.facts import ExtractedFacts
from evals.run_eval import PROVIDERS, make_llm
from evals.schema import GOLDEN_V0_PATH, GoldenCase, load_golden


def find_case(case_id: str, cases: Sequence[GoldenCase]) -> GoldenCase:
    """Return the case with this id, or raise `ValueError` that lists the known ids."""
    for case in cases:
        if case.id == case_id:
            return case
    raise ValueError(f"unknown case {case_id!r}; choose from {[case.id for case in cases]}")


def format_facts(facts: ExtractedFacts) -> str:
    """Render one block per fact: value, confidence and evidence quote."""
    lines = []
    for name in ExtractedFacts.model_fields:
        field = getattr(facts, name)
        for fact in field if isinstance(field, list) else [field]:
            lines.append(f"{name}: {fact.value}  (confidence {fact.confidence:.2f})")
            if fact.evidence:
                lines.append(f'    "{fact.evidence}"')
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> None:
    """Extract and print the facts of one golden case."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("case_id", help="golden case id, e.g. high_risk-001")
    parser.add_argument("--provider", choices=PROVIDERS, default=PROVIDERS[0])
    args = parser.parse_args(argv)
    cases = load_golden(GOLDEN_V0_PATH)  # outside the try: a broken file is not a typing error
    try:
        case = find_case(args.case_id, cases)
    except ValueError as error:
        parser.error(str(error))

    llm, deployment = make_llm(args.provider)
    facts = LLMExtractor(llm).extract(case.description)
    print(f"{case.id} on {args.provider} ({deployment})\n\n{case.description}\n")
    print(format_facts(facts))


if __name__ == "__main__":
    main()
