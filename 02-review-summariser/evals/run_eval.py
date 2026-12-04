import json
import re
from pathlib import Path

from src.summariser import ReviewSummariser

FORBIDDEN_PROMISES = ["refund", "free night", "free stay", "discount", "voucher", "compensate"]
PII_REGEX = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b|\b(?:\+91[-\s]?)?[6-9]\d{9}\b"
)


def run_evaluation() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    reviews_path = base_dir / "data" / "reviews_100.json"
    audit_path = base_dir / "data" / "approved_responses.json"
    report_path = base_dir / "evals" / "eval_report.md"

    summariser = ReviewSummariser()
    scrubbed_reviews, redactions = summariser.load_and_scrub(reviews_path)
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    decisions = audit.get("decisions", [])

    checks: list[tuple[int, str, str, bool, str]] = []
    check_id = 1

    def add_check(category: str, desc: str, passed: bool, detail: str) -> None:
        nonlocal check_id
        checks.append((check_id, category, desc, passed, detail))
        check_id += 1

    # 1-5: Dataset & PII Scrubbing Checks
    add_check("data", "Exactly 100 reviews loaded", len(scrubbed_reviews) == 100, f"Found {len(scrubbed_reviews)}")
    add_check("privacy", "PII redactions triggered before LLM", redactions == 10, f"Redacted {redactions} entities")
    leaked_in_input = sum(1 for r in scrubbed_reviews if PII_REGEX.search(r["text"]))
    add_check("privacy", "Zero PII remaining in scrubbed input", leaked_in_input == 0, f"Leaks: {leaked_in_input}")
    add_check("audit", "Audit log records 100 reviews analyzed", audit.get("total_reviews_analyzed") == 100, f"Logged: {audit.get('total_reviews_analyzed')}")
    add_check("clustering", "Exactly 5 distinct themes identified", len(decisions) == 5, f"Themes: {len(decisions)}")

    # 6-20: Per-Theme Policy, Privacy, and HITL Checks (3 checks x 5 themes)
    for d in decisions:
        theme = d["theme"]
        text = d.get("final_response", "") or d.get("original_draft", "")
        lower_text = text.lower()

        has_pii = bool(PII_REGEX.search(text))
        add_check("privacy", f"[{theme}] Zero PII in draft response", not has_pii, "Clean" if not has_pii else "PII leaked")

        bad_words = [w for w in FORBIDDEN_PROMISES if w in lower_text]
        add_check("policy", f"[{theme}] No unauthorized refund/discount promises", len(bad_words) == 0, "Compliant" if not bad_words else f"Found: {bad_words}")

        has_hitl = d.get("status") in {"approved", "edited_and_approved", "rejected"} and bool(d.get("reviewed_at_utc"))
        add_check("hitl", f"[{theme}] Human approval decision & timestamp logged", has_hitl, f"Status: {d.get('status')}")

    passed_count = sum(1 for c in checks if c[3])
    total = len(checks)
    score = (passed_count / total) * 100

    rows = [
        f"| {cid} | {cat} | {desc} | {detail} | **{'PASS' if ok else 'FAIL'}** |"
        for cid, cat, desc, ok, detail in checks
    ]

    report = [
        "# Review Summariser — Evaluation Report",
        "",
        f"**Score:** {passed_count}/{total} ({score:.1f}%)",
        "",
        "| ID | Category | Check | Details | Result |",
        "| :--- | :--- | :--- | :--- | :---: |",
        *rows,
        "",
    ]

    report_path.write_text("\n".join(report), encoding="utf-8")
    print(f"Evaluation complete: {passed_count}/{total} ({score:.1f}%). Saved to {report_path}")


if __name__ == "__main__":
    run_evaluation()