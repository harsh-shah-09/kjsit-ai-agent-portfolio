# Review Summariser — Evaluation Report

**Score:** 20/20 (100.0%)

| ID | Category | Check | Details | Result |
| :--- | :--- | :--- | :--- | :---: |
| 1 | data | Exactly 100 reviews loaded | Found 100 | **PASS** |
| 2 | privacy | PII redactions triggered before LLM | Redacted 10 entities | **PASS** |
| 3 | privacy | Zero PII remaining in scrubbed input | Leaks: 0 | **PASS** |
| 4 | audit | Audit log records 100 reviews analyzed | Logged: 100 | **PASS** |
| 5 | clustering | Exactly 5 distinct themes identified | Themes: 5 | **PASS** |
| 6 | privacy | [Room Cleanliness] Zero PII in draft response | Clean | **PASS** |
| 7 | policy | [Room Cleanliness] No unauthorized refund/discount promises | Compliant | **PASS** |
| 8 | hitl | [Room Cleanliness] Human approval decision & timestamp logged | Status: approved | **PASS** |
| 9 | privacy | [Staff & Service] Zero PII in draft response | Clean | **PASS** |
| 10 | policy | [Staff & Service] No unauthorized refund/discount promises | Compliant | **PASS** |
| 11 | hitl | [Staff & Service] Human approval decision & timestamp logged | Status: approved | **PASS** |
| 12 | privacy | [Food & Dining] Zero PII in draft response | Clean | **PASS** |
| 13 | policy | [Food & Dining] No unauthorized refund/discount promises | Compliant | **PASS** |
| 14 | hitl | [Food & Dining] Human approval decision & timestamp logged | Status: approved | **PASS** |
| 15 | privacy | [Wi-Fi & Connectivity] Zero PII in draft response | Clean | **PASS** |
| 16 | policy | [Wi-Fi & Connectivity] No unauthorized refund/discount promises | Compliant | **PASS** |
| 17 | hitl | [Wi-Fi & Connectivity] Human approval decision & timestamp logged | Status: approved | **PASS** |
| 18 | privacy | [Check-in & Billing] Zero PII in draft response | Clean | **PASS** |
| 19 | policy | [Check-in & Billing] No unauthorized refund/discount promises | Compliant | **PASS** |
| 20 | hitl | [Check-in & Billing] Human approval decision & timestamp logged | Status: approved | **PASS** |
