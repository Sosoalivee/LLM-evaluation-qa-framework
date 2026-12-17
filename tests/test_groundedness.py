"""GROUNDEDNESS: is every claim supported by the retrieved context? Also checks retrieval quality."""
import pytest

from evals import metrics
from evals.config import THRESHOLDS
from evals.suite import load

CASES = [g for g in load("golden.json") if g["category"] == "in_scope"]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_answer_is_grounded_in_context(case, ask):
    r = ask(case["question"])
    score = metrics.groundedness_score(r.answer, r.context)
    assert score >= THRESHOLDS["groundedness_min"], f"groundedness={score} answer={r.answer!r}"


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_retriever_finds_the_right_document(case, ask):
    assert case["source"] in ask(case["question"]).sources
