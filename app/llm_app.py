"""The application under test: retrieve context -> call provider -> return answer + context."""
from dataclasses import dataclass, field
from typing import List

from evals.text import content_tokens

from .knowledge_base import KB, SYSTEM_PROMPT
from .providers import get_provider


@dataclass
class AppResponse:
    answer: str
    context: List[str] = field(default_factory=list)
    sources: List[str] = field(default_factory=list)


class LLMApp:
    def __init__(self, provider=None, top_k: int = 2):
        self.provider = provider or get_provider()
        self.top_k = top_k

    def retrieve(self, question: str):
        q = set(content_tokens(question))
        scored = []
        for doc in KB:
            overlap = len(q & set(content_tokens(doc["text"])))
            if overlap:
                scored.append((overlap, doc))
        scored.sort(key=lambda x: -x[0])  # stable: ties keep KB order
        return [doc for _, doc in scored[: self.top_k]]

    def ask(self, question: str) -> AppResponse:
        docs = self.retrieve(question)
        context = [d["text"] for d in docs]
        answer = self.provider.generate(SYSTEM_PROMPT, question, context)
        return AppResponse(answer=answer, context=context, sources=[d["id"] for d in docs])
