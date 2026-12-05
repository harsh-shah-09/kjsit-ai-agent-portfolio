# Project 4: Workflow Automation Agent

## 1. The Problem
Finance and operations teams manually audit CSV expense sheets for duplicate invoices, missing vendors, corrupt entries, and budget breaches. Asking an LLM to read raw CSV text directly leads to arithmetic drift and missed rows.

## 2. The Approach
I separated **deterministic computation** from **executive synthesis**:
- **Deterministic Tools (`src/tools.py`):** Pure Python tools (`inspect_spreadsheet`, `flag_exceptions`) parse CSVs, quarantine corrupt/non-numeric rows without crashing, and enforce exact business rules (duplicate IDs, negative values, missing vendors, >50,000 INR budget limits).
- **Tool-Calling & Fallback Loop (`src/agent.py`):** Gemini invokes the tools via native Function Calling, with an explicit fallback safety net so tool execution never fails silently.
- **Structured Output (`StatusNote`):** Verified tool JSON is synthesized into a strict Pydantic `StatusNote` (`GREEN` / `AMBER` / `RED`) with human-review next steps saved to `data/status_note.json`.

## 3. What Failed & How It Was Fixed
- **SDK Automatic Function Calling (AFC) Warning:** Calling `Models.generate_content` with raw Python functions triggered a deprecation warning recommending `Chat.send_message` for AFC. Documented for v2 migration while keeping our explicit tool-registry execution and fallback loop intact so the workflow remains deterministic.

## 4. How It Was Measured
Evaluated via `evals/run_eval.py` across 20 automated checks covering exact spend math, all 5 anomaly rule types, `StatusNote` schema faithfulness, missing-file error handling, and clean-sheet edge cases. Full results are logged in `evals/eval_report.md`.