"""Interact with the sample support bot in a terminal."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.llm_app import LLMApp  # noqa: E402


def main() -> None:
    app = LLMApp()
    print("ShopEasy support bot. Type 'exit' or 'quit' to leave.")
    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue
        response = app.ask(question)
        print(f"Bot: {response.answer}\n")


if __name__ == "__main__":
    main()
