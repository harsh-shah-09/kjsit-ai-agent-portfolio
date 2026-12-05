import csv
from pathlib import Path
from typing import Any


def inspect_spreadsheet(file_path: str) -> dict[str, Any]:
    """Reads basic metadata (row count, columns, total valid spend) from a CSV spreadsheet."""
    path = Path(file_path)
    if not path.exists():
        return {"error": f"File not found: {file_path}"}

    valid_rows = 0
    corrupt_rows = 0
    total_spend = 0.0

    with path.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        for row in reader:
            try:
                amount = float(row.get("amount_inr", ""))
                if amount >= 0:
                    total_spend += amount
                    valid_rows += 1
                else:
                    corrupt_rows += 1
            except (ValueError, TypeError):
                corrupt_rows += 1

    return {
        "file_path": str(path.name),
        "columns": columns,
        "total_rows": valid_rows + corrupt_rows,
        "valid_rows": valid_rows,
        "corrupt_or_invalid_rows": corrupt_rows,
        "total_valid_spend_inr": round(total_spend, 2),
    }


def flag_exceptions(file_path: str, budget_limit: float = 50000.0) -> dict[str, Any]:
    """Scans a CSV expense sheet and flags all policy and data-integrity exceptions."""
    path = Path(file_path)
    if not path.exists():
        return {"error": f"File not found: {file_path}", "exceptions": []}

    exceptions: list[dict[str, Any]] = []
    seen_invoices: set[str] = set()

    with path.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2):
            inv_id = (row.get("invoice_id") or "").strip()
            vendor = (row.get("vendor") or "").strip()
            raw_amount = (row.get("amount_inr") or "").strip()

            # 1. Duplicate invoice check
            if inv_id and inv_id in seen_invoices:
                exceptions.append(
                    {
                        "row": row_num,
                        "invoice_id": inv_id,
                        "severity": "HIGH",
                        "rule": "DUPLICATE_INVOICE",
                        "detail": f"Invoice {inv_id} appears more than once.",
                    }
                )
            elif inv_id:
                seen_invoices.add(inv_id)

            # 2. Missing vendor check
            if not vendor:
                exceptions.append(
                    {
                        "row": row_num,
                        "invoice_id": inv_id or "UNKNOWN",
                        "severity": "MEDIUM",
                        "rule": "MISSING_VENDOR",
                        "detail": "Vendor name is empty.",
                    }
                )

            # 3. Amount parsing & budget checks
            try:
                amount = float(raw_amount)
            except ValueError:
                exceptions.append(
                    {
                        "row": row_num,
                        "invoice_id": inv_id or "UNKNOWN",
                        "severity": "HIGH",
                        "rule": "CORRUPT_AMOUNT",
                        "detail": f"Non-numeric amount value: '{raw_amount}'.",
                    }
                )
                continue

            if amount <= 0:
                exceptions.append(
                    {
                        "row": row_num,
                        "invoice_id": inv_id or "UNKNOWN",
                        "severity": "HIGH",
                        "rule": "INVALID_AMOUNT",
                        "detail": f"Amount must be positive; found {amount}.",
                    }
                )
            elif amount > budget_limit:
                exceptions.append(
                    {
                        "row": row_num,
                        "invoice_id": inv_id or "UNKNOWN",
                        "severity": "MEDIUM",
                        "rule": "OVER_BUDGET",
                        "detail": f"Amount {amount} INR exceeds limit of {budget_limit} INR.",
                    }
                )

    return {
        "file_path": str(path.name),
        "budget_limit_inr": budget_limit,
        "exception_count": len(exceptions),
        "exceptions": exceptions,
    }