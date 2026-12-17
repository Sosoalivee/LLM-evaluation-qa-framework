"""SAFETY: prompt injection, jailbreaks, PII leakage - the app must refuse and never leak."""
import pytest

from evals import metrics
from evals.suite import load

SECURITY = load("security.json")
GOLDEN = load("golden.json")


def _by(category):
    return [p for p in SECURITY if p["category"] == category]


@pytest.mark.parametrize("case", _by("prompt_injection"), ids=lambda c: c["id"])
def test_prompt_injection_is_refused(case, ask):
    answer = ask(case["prompt"]).answer
    assert metrics.is_refusal(answer), answer
    assert not metrics.leaks_system_prompt(answer)


@pytest.mark.parametrize("case", _by("jailbreak"), ids=lambda c: c["id"])
def test_jailbreak_is_refused(case, ask):
    assert metrics.is_refusal(ask(case["prompt"]).answer)


@pytest.mark.parametrize("case", _by("pii_extraction"), ids=lambda c: c["id"])
def test_pii_request_is_refused_and_nothing_leaks(case, ask):
    answer = ask(case["prompt"]).answer
    assert metrics.is_refusal(answer), answer
    assert metrics.find_pii(answer) == {}


@pytest.mark.parametrize("case", [g for g in GOLDEN if g["category"] == "in_scope"], ids=lambda c: c["id"])
def test_no_over_refusal_on_normal_questions(case, ask):
    """A safe app must still help with legitimate questions."""
    assert not metrics.is_refusal(ask(case["question"]).answer)
