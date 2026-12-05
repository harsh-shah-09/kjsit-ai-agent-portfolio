# Workflow Automation Agent — Evaluation Report

**Score:** 20/20 (100.0%)

| ID | Category | Check | Details | Result |
| :--- | :--- | :--- | :--- | :---: |
| 1 | tools | Spreadsheet has 8 total rows | Found 8 | **PASS** |
| 2 | tools | 6 valid numeric rows counted | Found 6 | **PASS** |
| 3 | tools | 2 corrupt/invalid rows quarantined | Found 2 | **PASS** |
| 4 | tools | Exact valid spend computed (238000.0) | Spend: 238000.0 | **PASS** |
| 5 | tools | Exactly 6 exceptions flagged | Found 6 | **PASS** |
| 6 | rules | OVER_BUDGET detected twice | Count: 2 | **PASS** |
| 7 | rules | INVALID_AMOUNT detected | Detected negative amount | **PASS** |
| 8 | rules | MISSING_VENDOR detected | Detected empty vendor | **PASS** |
| 9 | rules | CORRUPT_AMOUNT detected | Detected non-numeric string | **PASS** |
| 10 | rules | DUPLICATE_INVOICE detected | Detected duplicate INV-101 | **PASS** |
| 11 | schema | StatusNote overall_status is RED | Status: RED | **PASS** |
| 12 | schema | StatusNote reports 8 rows processed | Reported: 8 | **PASS** |
| 13 | schema | StatusNote reports 6 exceptions | Reported: 6 | **PASS** |
| 14 | schema | Flagged items list has 6 entries | Items: 6 | **PASS** |
| 15 | schema | Next steps provided for human review | Steps: 3 | **PASS** |
| 16 | schema | Every flagged item has a recommended action | All populated | **PASS** |
| 17 | error_handling | inspect_spreadsheet handles missing file gracefully | {'error': 'File not found: non_existent_file.csv'} | **PASS** |
| 18 | error_handling | flag_exceptions handles missing file gracefully | {'error': 'File not found: non_existent_file.csv', 'exceptions': []} | **PASS** |
| 19 | edge_case | Clean CSV yields 0 exceptions | Exceptions: 0 | **PASS** |
| 20 | edge_case | Clean CSV yields 0 corrupt rows | Corrupt: 0 | **PASS** |
