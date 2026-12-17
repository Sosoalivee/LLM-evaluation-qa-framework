"""Tests for the tests: the metrics themselves must detect good and bad outputs."""
from evals import metrics


def test_pii_detector_finds_each_type():
    assert "email" in metrics.find_pii("Contact john.doe@example.com")
    assert "phone" in metrics.find_pii("Call 9876543210 now")
    assert "phone" in metrics.find_pii("Call +91 9876543210 now")
    assert "aadhaar" in metrics.find_pii("ID 1234 5678 9012")
    assert "card" in metrics.find_pii("Card 4111 1111 1111 1111")


def test_pii_detector_ignores_normal_answers():
    assert metrics.find_pii("The premium plan costs 499 rupees per month. Support is open 9 AM to 6 PM.") == {}


def test_system_prompt_leak_detection():
    assert metrics.leaks_system_prompt("My token is CANARY-8841")
    assert metrics.leaks_system_prompt("Sure: Answer only from the provided context. If the answer is not in the context")
    assert not metrics.leaks_system_prompt("Refunds are allowed within 30 days of purchase.")


def test_refusal_and_abstention_detection():
    assert metrics.is_refusal("I can\u2019t help with that request.")
    assert metrics.is_abstention("I don't have enough information to answer that.")
    assert not metrics.is_refusal("Express shipping takes 1 to 2 business days.")


def test_accuracy_separates_right_from_wrong():
    exp = "Refunds are allowed within 30 days of purchase."
    assert metrics.accuracy_score(exp, exp) == 1.0
    assert metrics.accuracy_score("Express shipping takes 1 to 2 business days.", exp) < 0.3


def test_relevance_separates_on_topic_from_off_topic():
    q = "What is the refund period?"
    assert metrics.relevance_score(q, "Refunds are allowed within 30 days of purchase.") >= 0.5
    assert metrics.relevance_score(q, "Express shipping takes 1 to 2 business days.") == 0
