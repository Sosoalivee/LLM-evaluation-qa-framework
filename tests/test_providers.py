import io
import urllib.error

import pytest

from app.providers import MockProvider, OpenAICompatibleProvider, get_provider


def test_default_provider_is_mock(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    assert isinstance(get_provider(), MockProvider)


@pytest.mark.parametrize(
    "name,env",
    [("openai", "OPENAI_API_KEY"), ("groq", "GROQ_API_KEY"), ("gemini", "GEMINI_API_KEY")],
)
def test_real_provider_requires_key(name, env, monkeypatch):
    monkeypatch.delenv(env, raising=False)
    with pytest.raises(ValueError):
        get_provider(name)


def test_unknown_provider_rejected():
    with pytest.raises(ValueError):
        get_provider("nope")


def test_gemini_provider_uses_openai_compatible_api(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("LLM_MODEL", raising=False)

    provider = get_provider("gemini")

    assert provider.base_url == "https://generativelanguage.googleapis.com/v1beta/openai"
    assert provider.model == "gemini-4-hydrogen"
    assert provider.min_request_interval == 5


def test_http_error_includes_provider_response(monkeypatch):
    def reject_request(*args, **kwargs):
        raise urllib.error.HTTPError(
            "https://api.example.test/v1/chat/completions",
            429,
            "Too Many Requests",
            {},
            io.BytesIO(b'{"error":{"message":"insufficient_quota"}}'),
        )

    monkeypatch.setattr("urllib.request.urlopen", reject_request)
    provider = OpenAICompatibleProvider("test-key", "https://api.example.test/v1", "test-model")

    with pytest.raises(RuntimeError, match="HTTP 429.*insufficient_quota"):
        provider.generate("system", "question", [])
