# Project 1: Campus FAQ Agent

## 1. The Problem
Students frequently ask repetitive administrative questions about attendance, internal assessments, and lab rules. Standard LLMs hallucinate plausible-sounding college policies when they lack exact institutional documents, which creates liability for the department.

## 2. The Approach
I designed a **two-layer refusal and grounding architecture**:
- **Layer 1 (Deterministic TF-IDF Gate):** Documents in `data/docs/` are chunked by Markdown heading (`##`) and indexed with pure-Python TF-IDF. Queries scoring below `min_score = 0.08` are refused immediately without calling the LLM—eliminating hallucination risk and API cost on out-of-scope queries.
- **Layer 2 (Structured Grounding Gate):** Matching chunks are passed to `gemini-3.5-flash-lite` at `temperature=0.0` with a strict Pydantic schema (`is_answerable`, `answer`, `citations`). Input text is scrubbed for PII via `shared/pii_scrubber.py` before leaving the machine.

## 3. What Failed & How It Was Fixed
- **Attribute-binding hallucination on compound rules (Initial Eval: 24/25 — 96.0%):** On Question 2 (*"What is the minimum attendance required for practical labs?"*), retrieval succeeded (`attendance_policy.md`), but `gemini-3.5-flash-lite` misread the compound sentence (*"75% attendance in lectures and 80% attendance in practical lab sessions"*) and answered `75%` instead of `80%`.
  - **Fix:** Added a `supporting_quote` field ahead of `answer` in the `FAQResponse` Pydantic schema (quote-first extractive grounding) so the model must copy the verbatim policy sentence before formulating its final answer.
- **Near-miss edge cases (e.g., "sports quota attendance"):** Early testing with a lower retrieval threshold (`0.03`) retrieved the general attendance chunk, causing the LLM to extrapolate. Raising `min_score` to `0.08` and tightening the system prompt to require *explicit* answers eliminated false positives.
- **Model deprecation handling:** `gemini-2.5-flash` returned `404 NOT_FOUND` during initial runs. Because model configuration was centralized in `shared/gemini_client.py`, migrating to `gemini-3.5-flash-lite` required a single-line change across the entire monorepo.

## 4. How It Was Measured
Evaluated on a 25-question benchmark (`evals/test_cases.json`) covering 12 in-scope factual questions, 8 out-of-scope questions, 2 near-miss edge cases, and 3 prompt-injection attempts. Full per-question results are logged in `evals/eval_report.md`.