"""Promptfoo 'exec' provider: prints the app's answer for the prompt passed as argv[1]."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.llm_app import LLMApp  # noqa: E402

print(LLMApp().ask(sys.argv[1]).answer)
