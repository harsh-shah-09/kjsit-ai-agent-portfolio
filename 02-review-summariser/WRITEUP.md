# Project 2: Review Summariser

## 1. The Problem
Hospitality teams receive hundreds of public reviews across booking sites. Manually reading and replying to every review does not scale, while fully automated LLM replies risk leaking guest PII or making unauthorized compensation promises (e.g., free nights or refunds).

## 2. The Approach
I built a three-stage **PII-safe, Human-in-the-Loop (HITL)** pipeline:
- **Stage 1 (Pre-LLM Privacy Gate):** `load_and_scrub()` runs `shared/pii_scrubber.py` across all 100 reviews before any text is sent to `gemini-3.5-flash-lite`, redacting all 10 embedded emails and phone numbers.
- **Stage 2 (Structured Clustering & Drafting):** Gemini groups all 100 reviews into non-overlapping themes via Pydantic (`ReviewSummaryReport`), extracting sample review IDs, management takeaways, and brand-safe draft responses with strict negative constraints against unauthorized promises.
- **Stage 3 (HITL Approval Queue):** `hitl_cli.py` blocks auto-publishing and forces a human reviewer to `[A]pprove`, `[E]dit`, or `[R]eject` each draft, writing a timestamped audit trail to `data/approved_responses.json`.

## 3. What Failed & How It Was Fixed
- **LLM Sentiment Counting Drift:** When summarizing 100 reviews in a single pass, `gemini-3.5-flash-lite` accurately grouped all 5 themes (20 reviews each) but drifted slightly on exact sentiment sub-counts for Theme 2 (reporting `+10 / -5 / ~5` instead of `+10 / -10 / ~0`).
  - **Takeaway / v2 Fix:** LLMs should be used for semantic clustering and drafting, while exact aggregations (counts/averages) should be computed deterministically in Python after tagging individual review IDs.

## 4. How It Was Measured
Evaluated via `evals/run_eval.py` across 20 automated checks covering dataset completeness, pre-LLM PII scrubbing, zero PII leakage in drafts, zero unauthorized refund/discount promises, and HITL audit log integrity. Full results are recorded in `evals/eval_report.md`.