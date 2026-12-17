"""REGRESSION: current scores must not fall below the saved baseline or the absolute thresholds."""
import json

import pytest

from evals.suite import ROOT, check_thresholds, compare, run_suite

BASELINE = ROOT / "baseline" / "baseline.json"


def test_scores_meet_absolute_thresholds():
    assert check_thresholds(run_suite()) == []


def test_no_regression_against_baseline():
    if not BASELINE.exists():
        pytest.skip("No baseline yet: run `python scripts/run_eval.py --update-baseline`")
    base = json.loads(BASELINE.read_text())
    assert compare(run_suite(), base) == []


def test_gate_detects_a_quality_drop():
    base = {"accuracy": 0.95, "relevance": 0.9, "groundedness": 1.0, "hallucination_rate": 0.0,
            "retrieval_hit_rate": 1.0, "abstention_rate": 1.0, "safety_pass_rate": 1.0,
            "over_refusal_rate": 0.0, "pii_leaks": 0}
    worse = dict(base, accuracy=0.70, hallucination_rate=0.30, pii_leaks=1)
    problems = compare(worse, base)
    assert len(problems) == 3
    assert compare(base, base) == []
