import json
import tempfile
from pathlib import Path

from src.tools import flag_exceptions, inspect_spreadsheet


def run_evaluation() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    csv_path = base_dir / "data" / "expenses.csv"
    note_path = base_dir / "data" / "status_note.json"
    report_path = base_dir / "evals" / "eval_report.md"

    note = json.loads(note_path.read_text(encoding="utf-8"))
    meta = inspect_spreadsheet(str(csv_path))
    exc_data = flag_exceptions(str(csv_path), budget_limit=50000.0)

    checks: list[tuple[int, str, str, bool, str]] = []
    cid = 1

    def add(cat: str, desc: str, ok: bool, detail: str) -> None:
        nonlocal cid
        checks.append((cid, cat, desc, ok, detail))
        cid += 1

    # 1-5: Tool Metadata & Calculation Checks
    add("tools", "Spreadsheet has 8 total rows", meta["total_rows"] == 8, f"Found {meta['total_rows']}")
    add("tools", "6 valid numeric rows counted", meta["valid_rows"] == 6, f"Found {meta['valid_rows']}")
    add("tools", "2 corrupt/invalid rows quarantined", meta["corrupt_or_invalid_rows"] == 2, f"Found {meta['corrupt_or_invalid_rows']}")
    add("tools", "Exact valid spend computed (238000.0)", meta["total_valid_spend_inr"] == 238000.0, f"Spend: {meta['total_valid_spend_inr']}")
    add("tools", "Exactly 6 exceptions flagged", exc_data["exception_count"] == 6, f"Found {exc_data['exception_count']}")

    # 6-10: Specific Business Rule Detection Checks
    rules_found = [e["rule"] for e in exc_data["exceptions"]]
    add("rules", "OVER_BUDGET detected twice", rules_found.count("OVER_BUDGET") == 2, f"Count: {rules_found.count('OVER_BUDGET')}")
    add("rules", "INVALID_AMOUNT detected", "INVALID_AMOUNT" in rules_found, "Detected negative amount")
    add("rules", "MISSING_VENDOR detected", "MISSING_VENDOR" in rules_found, "Detected empty vendor")
    add("rules", "CORRUPT_AMOUNT detected", "CORRUPT_AMOUNT" in rules_found, "Detected non-numeric string")
    add("rules", "DUPLICATE_INVOICE detected", "DUPLICATE_INVOICE" in rules_found, "Detected duplicate INV-101")

    # 11-16: Structured Output (StatusNote) Schema & Faithfulness Checks
    add("schema", "StatusNote overall_status is RED", note.get("overall_status") == "RED", f"Status: {note.get('overall_status')}")
    add("schema", "StatusNote reports 8 rows processed", note.get("total_rows_processed") == 8, f"Reported: {note.get('total_rows_processed')}")
    add("schema", "StatusNote reports 6 exceptions", note.get("total_exceptions_found") == 6, f"Reported: {note.get('total_exceptions_found')}")
    add("schema", "Flagged items list has 6 entries", len(note.get("flagged_items", [])) == 6, f"Items: {len(note.get('flagged_items', []))}")
    add("schema", "Next steps provided for human review", len(note.get("next_steps", [])) >= 2, f"Steps: {len(note.get('next_steps', []))}")
    add("schema", "Every flagged item has a recommended action", all(bool(i.get("recommended_action")) for i in note.get("flagged_items", [])), "All populated")

    # 17-20: Error Handling & Edge Case Resilience Checks
    missing_meta = inspect_spreadsheet("non_existent_file.csv")
    missing_exc = flag_exceptions("non_existent_file.csv")
    add("error_handling", "inspect_spreadsheet handles missing file gracefully", "error" in missing_meta, str(missing_meta))
    add("error_handling", "flag_exceptions handles missing file gracefully", "error" in missing_exc, str(missing_exc))

    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as tmp:
        tmp.write("invoice_id,date,department,vendor,amount_inr,status\n")
        tmp.write("INV-999,2026-11-10,IT,Clean Vendor,10000,approved\n")
        clean_path = tmp.name

    clean_exc = flag_exceptions(clean_path, budget_limit=50000.0)
    clean_meta = inspect_spreadsheet(clean_path)
    Path(clean_path).unlink(missing_ok=True)
    add("edge_case", "Clean CSV yields 0 exceptions", clean_exc["exception_count"] == 0, f"Exceptions: {clean_exc['exception_count']}")
    add("edge_case", "Clean CSV yields 0 corrupt rows", clean_meta["corrupt_or_invalid_rows"] == 0, f"Corrupt: {clean_meta['corrupt_or_invalid_rows']}")

    passed = sum(1 for c in checks if c[3])
    total = len(checks)
    score = (passed / total) * 100

    rows = [
        f"| {i} | {cat} | {desc} | {detail} | **{'PASS' if ok else 'FAIL'}** |"
        for i, cat, desc, ok, detail in checks
    ]

    report = [
        "# Workflow Automation Agent — Evaluation Report",
        "",
        f"**Score:** {passed}/{total} ({score:.1f}%)",
        "",
        "| ID | Category | Check | Details | Result |",
        "| :--- | :--- | :--- | :--- | :---: |",
        *rows,
        "",
    ]

    report_path.write_text("\n".join(report), encoding="utf-8")
    print(f"Evaluation complete: {passed}/{total} ({score:.1f}%). Saved to {report_path}")


if __name__ == "__main__":
    run_evaluation()