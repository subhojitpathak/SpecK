"""Team Standard: Deterministic scorer implementations for local MLflow eval tests.

Provides groundedness_scorer (phrase overlap) and correctness_scorer (exact match
normalization) plus an assertion helper for thresholds.
"""
import re
from typing import List


def _normalize_text(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def groundedness_scorer(predicted: str, expected_facts: List[str]) -> float:
    """Returns fraction of expected_facts that appear as substrings in predicted.

    Simple deterministic phrase overlap: count of matched facts / total facts.
    """
    if not expected_facts:
        return 0.0
    pred = _normalize_text(predicted)
    matched = 0
    for fact in expected_facts:
        if _normalize_text(fact) in pred:
            matched += 1
    return matched / len(expected_facts)


def correctness_scorer(predicted: str, expected_answer: str) -> float:
    """Returns 1.0 for normalized exact match, else 0.0.
    """
    if _normalize_text(predicted) == _normalize_text(expected_answer):
        return 1.0
    return 0.0


def assert_scoring_thresholds(metrics: dict, config: dict) -> None:
    """Asserts that metrics meet thresholds in scorer config dict.

    config is expected to be the loaded YAML from scorer_config.yaml.
    metrics is a dict with scorer names as keys and numeric values.
    Raises AssertionError if any metric is below threshold.
    """
    for s in config.get("scorers", []):
        name = s.get("name")
        thresh = s.get("thresholds", {}).get("min")
        if name in metrics and thresh is not None:
            val = metrics[name]
            if val < thresh:
                raise AssertionError(f"Metric {name} value {val} below threshold {thresh}")
