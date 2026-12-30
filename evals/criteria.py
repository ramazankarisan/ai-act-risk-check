"""Loads the criteria map for the evals."""

from pathlib import Path

import yaml

from ai_act_check.rules import Criterion

CRITERIA_PATH = Path(__file__).resolve().parent.parent / "data" / "rules" / "criteria_map.yaml"


def load_criteria(path: Path = CRITERIA_PATH) -> list[Criterion]:
    """Load and validate the criteria map."""
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [Criterion.model_validate(row) for row in data["criteria"]]
