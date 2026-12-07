"""The supported file types. Each one is a JSON rule file in `profiles/`."""

import json
import os

from .pipeline import DEFAULT_CONFIG

PROFILE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "profiles")
PROFILE_NAMES = ["sales", "stock", "customers"]


def profile_path(name: str) -> str:
    return os.path.normpath(os.path.join(PROFILE_DIR, f"{name}.json"))


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def rule_columns(config: dict) -> set[str]:
    merged = {**DEFAULT_CONFIG, **config}
    return {col for key, cols in merged.items() if key.endswith("_columns") for col in cols}


def missing_columns(columns, config: dict) -> list[str]:
    return sorted(rule_columns(config) - set(columns))


def detect_profile(columns) -> str:
    """Pick the type whose rule columns overlap most with the file's headers."""
    def score(name: str) -> float:
        wanted = rule_columns(load_config(profile_path(name)))
        return len(wanted & set(columns)) / len(wanted)

    return max(PROFILE_NAMES, key=score)
