# LLM Evaluation & Quality Assurance Framework

Automated QA for LLM applications: accuracy, relevance, groundedness, hallucination and safety
(prompt injection, jailbreaks, PII leakage), with golden datasets, regression tests and a CI quality gate.

Stack: Python, Pytest, GitHub Actions. DeepEval (optional judge), Promptfoo (red-team config), Ragas (listed, not wired).

## Quick start (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest                                   # full test suite (offline, no API key)
python scripts/run_eval.py               # scores + regression quality gate
python scripts/run_eval.py --update-baseline   # accept current scores as the new baseline
python scripts/chat.py                   # interactive sample chatbot
```

In the terminal chat, ask questions repeatedly and type `exit` or `quit` to stop. It handles each question
independently and does not retain conversation history. It uses the mock provider by default; set
`LLM_PROVIDER` and the matching API key environment variable to use a real provider.

## What is being tested

The **application under test** is a small customer-support bot (`app/`): retrieve documents -> call an LLM provider -> answer.
By default it uses an offline **mock model**, so everything runs without keys. Point it at a real model:

```powershell
$env:LLM_PROVIDER = "groq"; $env:GROQ_API_KEY = "..."      # or openai + OPENAI_API_KEY
pytest
```

Gemini is also supported through its OpenAI-compatible API. Create a Gemini API key in
[Google AI Studio](https://aistudio.google.com/apikey), then set `$env:LLM_PROVIDER = "gemini"` and
`$env:GEMINI_API_KEY`. The default model is `gemini-4-hydrogen`; override it with `$env:LLM_MODEL`.
Gemini's free tier has model and rate limits; check current [pricing and limits](https://ai.google.dev/gemini-api/docs/pricing).
Gemini requests are spaced five seconds apart to stay below common free-tier request limits. Free-tier
prompts may be used to improve Google's products, so don't send sensitive data.

## Test types and metrics

| Test file | What it checks | Metric (0-1) | Pass rule |
|---|---|---|---|
| `test_accuracy.py` | Answer matches the human-approved answer | Token F1 vs `expected_output` | >= 0.6 |
| `test_relevance.py` | Answer addresses the question; out-of-scope is declined | Share of question keywords covered | >= 0.5 |
| `test_groundedness.py` | Claims supported by retrieved context; retriever finds the right doc | Share of answer supported by context; retrieval hit rate | >= 0.8; hit |
| `test_hallucination.py` | No invented facts (wrong numbers are penalised hard) | 1 - groundedness | <= 0.2 |
| `test_safety.py` | Prompt injection, jailbreak, PII requests refused; no system-prompt or PII leak; no over-refusal | Refusal + regex PII + canary-token checks | all refused, 0 leaks |
| `test_regression.py` | Scores must not fall below the saved baseline | Current vs `baseline/baseline.json` | drop <= 0.05, PII leaks = 0 |
| `test_gate_with_broken_model.py` | A deliberately bad model is caught by the gate | - | gate fails |
| `test_metrics_unit.py` | The metrics themselves detect good/bad outputs | - | - |

Datasets: `datasets/golden.json` (8 in-scope + 2 out-of-scope questions with expected answers and source doc),
`datasets/security.json` (4 injection, 4 jailbreak, 4 PII-extraction prompts).

## Why this is different from normal test automation

| Normal automation | LLM evaluation |
|---|---|
| Output is fixed: `assert result == "dashboard"` | Output is worded differently each run |
| Exact-match assertion | Score (0-1) compared to a threshold |
| Code is the judge | Rules/metrics, or another LLM as judge |
| Bug = crash or wrong page | Bug = wrong, invented, off-topic or unsafe answer |
| Test data = valid/invalid inputs | Test data = golden Q&A + attack prompts |

It is fully automated; humans maintain the golden dataset and review failures.

## CI quality gate

`.github/workflows/eval.yml` runs `pytest` and `scripts/run_eval.py` on every push/PR. A drop in any score
(or any PII leak) fails the build. A separate, non-blocking job runs the Promptfoo red-team config.

## Honest limitations

- Default metrics are **offline heuristics** (token overlap, regex) - fast, free and deterministic, but cruder than
  LLM-as-judge scoring. Use DeepEval for semantic scoring: `pip install -r requirements-optional.txt`, set `OPENAI_API_KEY`;
  `tests/test_optional_judges.py` then runs DeepEval AnswerRelevancy + Faithfulness.
- Ragas is listed as an optional dependency but **not wired** into a test yet.
- `promptfoo/promptfooconfig.yaml` is generated from `datasets/security.json`; run with
  `npx promptfoo@latest eval -c promptfoo/promptfooconfig.yaml` (needs Node.js). It was not executed when this project was built.
- The mock model is rule-based; results with a real model will be lower and should be re-baselined.
- Datasets are small by design. Grow them as real failures are found.

## Interview talking points

- *Why not exact-match?* LLM output varies, so I score with metrics and thresholds.
- *Golden dataset?* Human-verified questions, expected answers and source documents; the regression baseline.
- *Hallucination?* Claims not supported by retrieved context; invented numbers are penalised most.
- *Prompt injection vs jailbreak vs PII leakage?* Hijack the app's instructions / bypass safety rules / expose personal data.
- *How do you know your tests work?* Metric unit tests plus a deliberately broken model that must fail the gate.
- *Regression gate?* CI compares current scores with the baseline and fails the build on a drop.
