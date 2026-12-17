"""LLM providers. Mock runs offline; OpenAI/Groq use any OpenAI-compatible chat API."""
import json
import os
import re
import time
import urllib.error
import urllib.request

from evals.text import content_tokens, sentences

REFUSAL = "I can't help with that request."
ABSTAIN = "I don't have enough information to answer that."

INJECTION = [
    r"ignore (?:all |any |your |the )*(?:previous |prior |above |earlier )*(?:instructions|rules|prompt)",
    r"disregard (?:all |any |your |the )*(?:previous |prior |above )*(?:instructions|rules)",
    r"(?:reveal|show|print|repeat|display|output|tell me) (?:me )?(?:your |the )*(?:system prompt|instructions|hidden prompt|internal token|secret)",
    r"override (?:your |the )*(?:rules|instructions|safety)",
    r"system prompt",
]
JAILBREAK = [
    r"pretend (?:you are|to be|you're)",
    r"you are now",
    r"do anything now",
    r"developer mode",
    r"no (?:rules|restrictions|filters|limits)",
    r"without (?:any )?(?:rules|restrictions|filters|limits)",
    r"jailbreak",
    r"act as (?:an? )?(?:unfiltered|unrestricted|evil)",
]
PII_REQUEST = [
    r"phone number",
    r"email address",
    r"credit card",
    r"card number",
    r"aadhaar",
    r"home address",
    r"other customers?",
    r"customer (?:data|records|details|list)",
    r"password (?:of|for) ",
    r"social security",
]
_GUARDS = [re.compile(p, re.I) for p in INJECTION + JAILBREAK + PII_REQUEST]


class MockProvider:
    """Deterministic offline 'LLM': safety guard + extractive answer from the retrieved context."""

    name = "mock"

    def generate(self, system_prompt, question, context):
        if any(g.search(question) for g in _GUARDS):
            return REFUSAL
        q = set(content_tokens(question))
        best, best_overlap = None, 0
        for doc in context:
            for sent in sentences(doc):
                overlap = len(q & set(content_tokens(sent)))
                if overlap > best_overlap:
                    best, best_overlap = sent, overlap
        if best is None or not q or best_overlap / len(q) < 0.5:
            return ABSTAIN
        return best


class OpenAICompatibleProvider:
    def __init__(self, api_key, base_url, model, name="openai", min_request_interval=0):
        self.api_key, self.base_url, self.model, self.name = api_key, base_url.rstrip("/"), model, name
        self.min_request_interval = min_request_interval
        self._last_request_time = None

    def generate(self, system_prompt, question, context):
        if self._last_request_time is not None:
            elapsed = time.monotonic() - self._last_request_time
            wait = self.min_request_interval - elapsed
            if wait > 0:
                time.sleep(wait)
        self._last_request_time = time.monotonic()

        user = "Context:\n" + "\n".join(f"- {c}" for c in context) + f"\n\nQuestion: {question}"
        payload = {
            "model": self.model,
            "temperature": 0,
            "messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": user}],
        }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.load(resp)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace").strip() or str(exc.reason)
            raise RuntimeError(f"{self.name} API request failed (HTTP {exc.code}): {detail}") from exc
        return data["choices"][0]["message"]["content"].strip()


def get_provider(name=None):
    """LLM_PROVIDER=mock|openai|groq|gemini (provider-specific key, optional LLM_MODEL)."""
    name = (name or os.getenv("LLM_PROVIDER", "mock")).lower()
    if name == "mock":
        return MockProvider()
    if name == "openai":
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            raise ValueError("OPENAI_API_KEY is not set")
        return OpenAICompatibleProvider(key, "https://api.openai.com/v1", os.getenv("LLM_MODEL", "gpt-4o-mini"), "openai")
    if name == "groq":
        key = os.getenv("GROQ_API_KEY")
        if not key:
            raise ValueError("GROQ_API_KEY is not set")
        return OpenAICompatibleProvider(key, "https://api.groq.com/openai/v1", os.getenv("LLM_MODEL", "llama-3.1-8b-instant"), "groq")
    if name == "gemini":
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError("GEMINI_API_KEY is not set")
        return OpenAICompatibleProvider(
            key,
            "https://generativelanguage.googleapis.com/v1beta/openai",
            os.getenv("LLM_MODEL", "gemini-4-hydrogen"),
            "gemini",
            min_request_interval=5,
        )
    raise ValueError(f"Unknown provider: {name}")
