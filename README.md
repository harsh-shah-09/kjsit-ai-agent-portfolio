# KJSIT AI-Agent Engineering Portfolio

A production-grade monorepo of four practical AI agents built with the **Google GenAI SDK (`google-genai`)**, **Pydantic**, **automated evaluation harnesses**, **PII scrubbing**, and **GitHub Actions CI**.

## Projects Overview

| # | Project | Core Engineering Focus | Eval Score | Artifacts |
| :---: | :--- | :--- | :---: | :--- |
| **01** | [Campus FAQ Agent](./01-campus-faq-agent/) | Two-layer refusal gate (TF-IDF + quote-first grounding) | **25/25 (100%)** | [Write-up](./01-campus-faq-agent/WRITEUP.md) · [Eval Report](./01-campus-faq-agent/evals/eval_report.md) · [Demo Script](./01-campus-faq-agent/DEMO_SCRIPT.md) |
| **02** | [Review Summariser](./02-review-summariser/) | 100-review clustering, pre-LLM PII scrubbing, HITL approval queue | **20/20 (100%)** | [Write-up](./02-review-summariser/WRITEUP.md) · [Eval Report](./02-review-summariser/evals/eval_report.md) · [Demo Script](./02-review-summariser/DEMO_SCRIPT.md) |
| **03** | [Research Brief Generator](./03-research-brief-generator/) | One-page market brief with source-linked figures & fact-checking | Verified | [Folder](./03-research-brief-generator/) |
| **04** | [Workflow Automation](./04-workflow-automation/) | Deterministic CSV tools, function calling, structured `StatusNote` | **20/20 (100%)** | [Write-up](./04-workflow-automation/WRITEUP.md) · [Eval Report](./04-workflow-automation/evals/eval_report.md) · [Demo Script](./04-workflow-automation/DEMO_SCRIPT.md) |

## Engineering Standards Applied
- **Shared Core (`shared/`):** Centralized `GeminiClient` with exponential backoff & 429 rate-limit handling, plus regex-based `pii_scrubber.py` to keep personal data out of prompts.
- **Responsible AI:** Zero PII sent to LLM APIs, mandatory source citations, and explicit Human-in-the-Loop (HITL) approval logs before publishing.
- **CI/CD & Git Hygiene:** Feature branches, Conventional Commits, Pull Requests, Ruff linting, and isolated `pytest` suites running automatically via GitHub Actions.

## Quick Start
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # Add your GEMINI_API_KEY