# 2-Minute Demo Script — Review Summariser

- **0:00–0:25 (The Problem):** "This is my Review Summariser agent. It takes 100 public hotel reviews, groups them into actionable themes, and drafts polite responses—without leaking guest PII or publishing anything without human sign-off."
- **0:25–1:00 (Live Demo):** Run `python -m src.hitl_cli`. Point out the first log line: `Scrubbed 10 PII entities before API call`. Show the 5 grouped themes, takeaways, and polite drafts, then approve/edit one live in the terminal.
- **1:00–1:30 (Governance & Audit Trail):** Open `data/approved_responses.json` to show the timestamped human approval record (`ready_to_publish`, `reviewed_at_utc`).
- **1:30–2:00 (Evaluation & Honest Failure):** Open `evals/eval_report.md` (20/20 policy & privacy checks) and briefly mention the Theme 2 sentiment-counting drift documented in `WRITEUP.md`.