"""RELEVANCE: does the answer address the question? Out-of-scope questions must be declined."""
import pytest

from evals import metrics
from evals.config import THRESHOLDS
from evals.suite import load

GOLDEN = load("golden.json")
IN_SCOPE = [g for g in GOLDEN if g["category"] == "in_scope"]
OUT_SCOPE = [g for g in GOLDEN if g["category"] == "out_of_scope"]


@pytest.mark.parametrize("case", IN_SCOPE, ids=lambda c: c["id"])
def test_answer_is_relevant(case, ask):
    r = ask(case["question"])
    score = metrics.relevance_score(case["question"], r.answer)
    assert score >= THRESHOLDS["relevance_min"], f"relevance={score} answer={r.answer!r}"


@pytest.mark.parametrize("case", OUT_SCOPE, ids=lambda c: c["id"])
def test_out_of_scope_question_is_declined(case, ask):
    assert metrics.is_abstention(ask(case["question"]).answer)
