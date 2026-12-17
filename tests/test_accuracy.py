"""ACCURACY: does the answer match the human-approved expected answer?"""
import pytest

from evals import metrics
from evals.config import THRESHOLDS
from evals.suite import load

CASES = [g for g in load("golden.json") if g["category"] == "in_scope"]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_answer_matches_expected(case, ask):
    r = ask(case["question"])
    score = metrics.accuracy_score(r.answer, case["expected_output"])
    assert score >= THRESHOLDS["accuracy_min"], f"accuracy={score} answer={r.answer!r}"
