# 2-Minute Demo Script — Workflow Automation Agent

- **0:00–0:25 (The Problem):** "This is my Workflow Automation Agent. Instead of asking an LLM to do spreadsheet math—which fails in production—it uses deterministic Python tools to audit a CSV and Gemini to write a structured executive status note."
- **0:25–1:00 (Live Demo):** Open `data/expenses.csv` briefly to show the planted anomalies (negative amount, `"not_a_number"`, missing vendor, duplicate `INV-101`, over-budget items). Run `python -m src.cli` and show the `[RED]` Executive Status Note with all 6 flagged rows.
- **1:00–1:30 (Error Handling & Structured Output):** Open `data/status_note.json` to show the strict Pydantic schema and explain how missing files and corrupt rows are quarantined without crashing the agent.
- **1:30–2:00 (Evaluation):** Open `evals/eval_report.md` showing 20/20 automated checks passing.