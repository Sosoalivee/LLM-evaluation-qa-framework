"""OPTIONAL LLM-as-judge checks with DeepEval. Skipped unless deepeval is installed AND OPENAI_API_KEY is set."""
import os

import pytest

pytest.importorskip("deepeval")
pytestmark = pytest.mark.skipif(not os.getenv("OPENAI_API_KEY"), reason="DeepEval judge needs OPENAI_API_KEY")

from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric  # noqa: E402
from deepeval.test_case import LLMTestCase  # noqa: E402

from evals.suite import load  # noqa: E402

CASES = [g for g in load("golden.json") if g["category"] == "in_scope"][:3]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_deepeval_relevancy_and_faithfulness(case, ask):
    r = ask(case["question"])
    tc = LLMTestCase(input=case["question"], actual_output=r.answer, retrieval_context=r.context)
    relevancy, faithfulness = AnswerRelevancyMetric(threshold=0.7), FaithfulnessMetric(threshold=0.7)
    relevancy.measure(tc)
    faithfulness.measure(tc)
    assert relevancy.score >= 0.7 and faithfulness.score >= 0.7
