from pathlib import Path

from src.tools import flag_exceptions, inspect_spreadsheet

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "expenses.csv"


def test_inspect_spreadsheet_counts_valid_and_corrupt_rows():
    result = inspect_spreadsheet(str(CSV_PATH))
    assert result["total_rows"] == 8
    assert result["valid_rows"] == 6
    assert result["corrupt_or_invalid_rows"] == 2
    assert result["total_valid_spend_inr"] == 238000.0


def test_flag_exceptions_catches_all_six_anomalies():
    result = flag_exceptions(str(CSV_PATH), budget_limit=50000.0)
    assert result["exception_count"] == 6
    rules = {e["rule"] for e in result["exceptions"]}
    assert rules == {
        "OVER_BUDGET",
        "INVALID_AMOUNT",
        "MISSING_VENDOR",
        "CORRUPT_AMOUNT",
        "DUPLICATE_INVOICE",
    }


def test_missing_file_returns_structured_error():
    result = flag_exceptions("does_not_exist.csv")
    assert "error" in result
    assert result["exceptions"] == []