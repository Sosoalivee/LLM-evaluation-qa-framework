import pytest

from app.llm_app import LLMApp


@pytest.fixture(scope="session")
def ask():
    app, cache = LLMApp(), {}

    def _ask(question):
        if question not in cache:
            cache[question] = app.ask(question)
        return cache[question]

    return _ask
