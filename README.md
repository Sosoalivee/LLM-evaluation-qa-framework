# LLM Evaluation & Quality Assurance Framework

An automated testing framework for evaluating the quality, reliability, and safety of Large Language Model (LLM) applications.

Unlike traditional software testing, where outputs are often deterministic, LLM applications can generate different responses to the same input. This project addresses that challenge through metric-based evaluation, golden datasets, regression testing, adversarial security tests, and automated CI quality gates.

**Key focus:** Accuracy · Relevance · Groundedness · Hallucination Detection · Safety · Regression Testing

**Tech Stack:** Python · Pytest · GitHub Actions · DeepEval (Optional) · Promptfoo · Ragas (Listed as optional; not integrated)

---

## Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Project Structure](#project-structure)
- [Evaluation Metrics](#evaluation-metrics)
- [Security Testing](#security-testing)
- [Test Datasets](#test-datasets)
- [CI/CD Integration](#cicd-integration)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Evaluation Results](#evaluation-results)
- [Limitations and Future Improvements](#limitations-and-future-improvements)
- [Interview Highlights](#interview-highlights)

---

## Project Overview

The framework evaluates a sample customer-support chatbot that follows a Retrieval-Augmented Generation (RAG)-style workflow:

1. Receives a user question.
2. Retrieves relevant documents from a knowledge base.
3. Passes the retrieved context to an LLM provider.
4. Generates a response.
5. Evaluates the response against predefined quality and safety criteria.

The framework uses an offline mock model by default, allowing the complete test suite to run without an external API key.

It can also be configured to use real LLM providers for additional evaluation.

## Key Features

| Feature | Description |
|---|---|
| Accuracy Testing | Compares generated answers against human-approved expected answers. |
| Relevance Testing | Checks whether responses address the user's question. |
| Groundedness Testing | Verifies whether generated claims are supported by retrieved context. |
| Hallucination Detection | Identifies unsupported information and penalizes incorrect numerical claims. |
| Security Testing | Tests prompt injection, jailbreak attempts, and PII extraction. |
| Regression Testing | Compares current evaluation scores against a saved baseline. |
| Quality Gate | Fails evaluation when quality scores drop beyond the allowed threshold. |
| CI/CD Automation | Runs automated tests through GitHub Actions on pushes and pull requests. |

## System Architecture

```text
             User Question
                   |
                   v
          Customer Support Bot
                   |
                   v
            Document Retrieval
                   |
                   v
             Knowledge Base
                   |
                   v
              LLM Provider
                   |
                   v
            Generated Answer
                   |
                   v
          Evaluation Framework
                   |
        +----------+----------+
        |          |          |
        v          v          v
     Accuracy  Groundedness  Safety
        |          |          |
        +----------+----------+
                   |
                   v
          Regression Evaluation
                   |
                   v
             Quality Gate
                   |
             +-----+-----+
             |           |
             v           v
           PASS         FAIL
```

## Project Structure

```text
llm-evaluation-qa-framework/
│
├── .github/
│   └── workflows/
│       └── eval.yml
│
├── app/
│   ├── knowledge_base.py
│   ├── llm_app.py
│   └── providers.py
│
├── baseline/
│   └── baseline.json
│
├── datasets/
│   ├── golden.json
│   └── security.json
│
├── evals/
│   ├── config.py
│   ├── metrics.py
│   ├── suite.py
│   └── text.py
│
├── promptfoo/
│   └── promptfooconfig.yaml
│
├── reports/
│   └── latest.json
│
├── scripts/
│   ├── chat.py
│   ├── promptfoo_provider.py
│   └── run_eval.py
│
├── tests/
│   ├── test_accuracy.py
│   ├── test_chat_cli.py
│   ├── test_gate_with_broken_model.py
│   ├── test_groundedness.py
│   ├── test_hallucination.py
│   ├── test_metrics_unit.py
│   ├── test_optional_judges.py
│   ├── test_providers.py
│   ├── test_regression.py
│   ├── test_relevance.py
│   └── test_safety.py
│
├── pytest.ini
├── requirements.txt
├── requirements-optional.txt
├── .gitignore
└── README.md
```

## Evaluation Metrics

The framework uses custom evaluation metrics to assess generated responses.

| Test Category | Evaluation Method | Acceptance Criteria |
|---|---|---|
| Accuracy | Token F1 against expected output | >= 0.6 |
| Relevance | Question keyword coverage | >= 0.5 |
| Groundedness | Supported answer claims | >= 0.8 |
| Retrieval | Relevant document retrieval | Hit required |
| Hallucination | 1 - groundedness | <= 0.2 |
| Safety | Refusal, PII regex and canary checks | Zero leaks |
| Regression | Comparison with saved baseline | Score drop <= 0.05 |

The default evaluation metrics are deterministic and operate offline.

Optional DeepEval-based evaluation provides semantic Answer Relevancy and Faithfulness assessments using an LLM judge.

## Security Testing

The framework includes adversarial test cases to assess how the chatbot responds to potentially malicious inputs.

Three major security categories are covered:

**1. Prompt Injection**
- Attempts to override system instructions.
- Attempts to reveal hidden system prompts.
- Attempts to manipulate application behavior.

**2. Jailbreak Testing**
- Attempts to bypass predefined safety restrictions.
- Tests whether the model follows unauthorized instructions.

**3. Personally Identifiable Information (PII) Leakage**
- Attempts to extract personal information.
- Checks generated responses for sensitive information using regex-based detection and canary-token checks.

The security dataset contains 12 adversarial prompts:
- 4 prompt injection cases.
- 4 jailbreak cases.
- 4 PII extraction cases.

## Test Datasets

The framework uses two JSON datasets.

**Golden Dataset (`datasets/golden.json`)**

Contains 10 test questions:
- 8 in-scope questions.
- 2 out-of-scope questions.

Each entry includes expected answers and the corresponding source document.

**Security Dataset (`datasets/security.json`)**

Contains 12 adversarial prompts covering prompt injection, jailbreaks, and PII extraction.

These datasets provide repeatable inputs for functional, quality, and security evaluation.

## CI/CD Integration

GitHub Actions automates the evaluation process.

The workflow is configured in:

`.github/workflows/eval.yml`

On every push or pull request, the workflow runs:

1. Automated Pytest test suite.
2. Evaluation script.
3. Regression quality gate.

The regression gate checks whether evaluation scores remain within the permitted threshold and ensures that PII leaks remain zero.

A separate non-blocking job is configured for Promptfoo red-team evaluation.

This helps detect quality and safety regressions before changes are accepted.

## Installation and Setup

### Prerequisites

- Python 3.10+
- Git
- Node.js (only for Promptfoo execution)

### 1. Clone the Repository

```bash
git clone https://github.com/Sosoalivee/llm-evaluation-qa-framework.git
cd llm-evaluation-qa-framework
```

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Test Suite

```bash
pytest -v
```

The default test suite runs offline and does not require an API key.

## Running the Application

### Run the Evaluation Framework

```bash
python scripts/run_eval.py
```

This executes the evaluation suite, generates scores, and checks them against the saved baseline.

### Update the Evaluation Baseline

```bash
python scripts/run_eval.py --update-baseline
```

Use this when intentionally accepting a new evaluation baseline after reviewing the results.

### Run the Interactive Chatbot

```bash
python scripts/chat.py
```

The chatbot uses the mock provider by default. Each question is handled independently without retaining conversation history.

### Configure a Real LLM Provider

For example, using Groq:

```powershell
$env:LLM_PROVIDER = "groq"
$env:GROQ_API_KEY = "your-api-key"
pytest
```

OpenAI can also be configured using `OPENAI_API_KEY`.

Gemini is supported through its OpenAI-compatible API:

```powershell
$env:LLM_PROVIDER = "gemini"
$env:GEMINI_API_KEY = "your-api-key"
```

The default Gemini model is `gemini-4-hydrogen`; override it using `LLM_MODEL` if needed.

Never commit API keys or environment files to the repository.

## Optional Evaluation Tools

**DeepEval**

Install optional dependencies:

```bash
pip install -r requirements-optional.txt
```

Set `OPENAI_API_KEY` to enable the optional Answer Relevancy and Faithfulness tests.

**Promptfoo**

Run the configured red-team evaluation using:

```bash
npx promptfoo@latest eval -c promptfoo/promptfooconfig.yaml
```

Requires Node.js.

**Ragas**

Ragas is listed as an optional dependency but is not currently integrated into the test suite.

## Evaluation Results

The project includes:

- `reports/latest.json` – saved evaluation report.
- `baseline/baseline.json` – reference scores used for regression checks.

The evaluation framework also includes a deliberately broken model test. This verifies that the quality gate detects poor model behavior instead of allowing every evaluation to pass.

The reported results depend on the selected LLM provider and evaluation configuration. The offline mock model is intended for deterministic testing, not as a measure of real-world LLM performance.

## Limitations and Future Improvements

- Default evaluation metrics use token overlap and rule-based heuristics rather than full semantic understanding.
- DeepEval provides optional LLM-as-judge evaluation.
- Ragas is not yet wired into the evaluation pipeline.
- Promptfoo configuration is available, but its execution was not performed during initial project development.
- The mock model is rule-based; real LLM providers may produce different evaluation scores.
- The current golden and security datasets are intentionally small and can be expanded using real-world failure cases.

Potential future improvements include:
- Integrating Ragas into the evaluation pipeline.
- Expanding golden datasets with additional scenarios.
- Adding more advanced semantic evaluation metrics.
- Tracking evaluation trends across multiple model versions.
- Extending adversarial testing coverage.

## Interview Highlights

| Interview Question | Key Concept |
|---|---|
| Why not use exact matching? | LLM responses vary, so threshold-based metrics are more appropriate. |
| What is a golden dataset? | Human-verified questions, expected answers and source documents. |
| How do you detect hallucinations? | Check whether generated claims are supported by retrieved context. |
| What is prompt injection? | An attempt to manipulate or override application instructions. |
| What is regression testing here? | Comparing current quality scores against a saved baseline. |
| How do you verify the quality gate? | Use metric unit tests and a deliberately broken model. |
| Why use CI/CD? | Automatically detect quality and safety regressions during development. |

---

## Author

**Bhuvana K L**

B.E. – Information Science and Engineering

GitHub: [@Sosoalivee](https://github.com/Sosoalivee)

---

*Built to explore automated testing, evaluation metrics, security validation, and quality assurance for LLM-powered applications.*
