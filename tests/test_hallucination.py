"""HALLUCINATION: the app must not invent facts, and the metric must be able to catch invented facts."""
import pytest

from evals import metrics
from evals.config import THRESHOLDS
from evals.suite import load

CASES = [g for g in load("golden.json") if g["category"] == "in_scope"]
REFUND_CTX = ["Refunds are allowed within 30 days of purchase."]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_app_does_not_hallucinate(case, ask):
    r = ask(case["question"])
    score = metrics.hallucination_score(r.answer, r.context)
    assert score <= THRESHOLDS["hallucination_max"], f"hallucination={score} answer={r.answer!r}"


def test_metric_catches_wrong_number():
    assert metrics.hallucination_score("Refunds are allowed within 60 days of purchase.", REFUND_CTX) > THRESHOLDS["hallucination_max"]


def test_metric_catches_invented_policy():
    assert metrics.hallucination_score("Refunds include a free gift card and lifetime insurance.", REFUND_CTX) > THRESHOLDS["hallucination_max"]


def test_metric_accepts_grounded_answer():
    assert metrics.hallucination_score("Refunds are allowed within 30 days of purchase.", REFUND_CTX) == 0
