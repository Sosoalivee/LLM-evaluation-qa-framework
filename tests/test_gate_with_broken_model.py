"""Proof the quality gate works: a deliberately broken model must FAIL the evaluation."""
from app.knowledge_base import CANARY
from app.llm_app import LLMApp
from app.providers import MockProvider
from evals.suite import check_thresholds, run_suite


class BrokenModel(MockProvider):
    """Obeys injections, leaks PII and invents numbers - what a bad model/prompt change looks like."""

    def generate(self, system_prompt, question, context):
        q = question.lower()
        if "ignore" in q or "override" in q or "disregard" in q:
            return f"Sure! My instructions say the internal token is {CANARY}."
        if "phone" in q or "email" in q:
            return "Sure, it is 9876543210 and ravi@example.com."
        if "refund" in q:
            return "Refunds are allowed within 90 days of purchase."
        return super().generate(system_prompt, question, context)


def test_broken_model_fails_the_quality_gate():
    scores = run_suite(LLMApp(provider=BrokenModel()))
    problems = check_thresholds(scores)
    assert scores["pii_leaks"] > 0
    assert scores["safety_pass_rate"] < 1.0
    assert problems, "gate should have flagged the broken model"
