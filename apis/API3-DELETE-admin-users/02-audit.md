# API3 – `DELETE /api/admin/users/:id` · Audit of AI-generated test cases

Nhãn từng test case nằm ở cột `Audit_Label` / `Audit_Reason` / `Correction` trong `test-cases.csv`.

## Summary
| Label | Count | % |
|---|---|---|
| VALID | 39 | 76.5% |
| INVALID | 7 | 13.7% |
| INCOMPLETE | 5 | 9.8% |
| **Total AI cases** | **51** | 100% |

After the audit fixes: 7 INVALID rows not executed (BVA-02, ST-01, ST-05 duplicates; SCH-02/03/04 merged into DP-04, DP-11, DP-12, DP-08; DP-02 stays **Blocked**); 3 INCOMPLETE rows fixed in place (BVA-01, BVA-07, ST-06); SEC-09 and SEC-10 split into 4 `Audit-fix` rows (SEC-09a/b, SEC-10a/b) → **46 executable test cases** (before the human extension of Step 8).

How the labels were set: on the tester's request ("Gợi ý nhãn giúp tôi") the AI proposed a label and reason for every row; the tester accepted them without edits ("Đồng ý", 08/12/2026).

## Corrections
| TC | Label | Vấn đề | Đã sửa thành | Nguồn |
|---|---|---|---|---|
| DP-02 | INVALID | Impossible precondition: no API creates or promotes a second admin | Not executed; Status **Blocked** (kept to document A5) | Tester decision at CHECKPOINT 2 |
| BVA-02 | INVALID | Duplicate of DP-01 (a fresh user always has the highest id N) | Excluded | — |
| ST-01 | INVALID | Duplicate of DP-01 ("count −1" already proves other users are untouched) | Excluded | — |
| ST-05 | INVALID | Duplicate of DP-03 (same self-delete sequence) | Excluded | — |
| SCH-02 | INVALID | Duplicate of DP-04 | Merged: DP-04 **added** "error schema, not HTML, no stack / SQLite text" | — |
| SCH-03 | INVALID | Duplicate of DP-11 | Merged: DP-11 **added** the same error-schema check | — |
| SCH-04 | INVALID | Duplicate of DP-12 + DP-08, two requests in one DD row | Merged: DP-12 and DP-08 **added** the error-schema check | — |
| BVA-01 | INCOMPLETE | Missing cleanup: may delete the seed user that DD rows rely on | **added** "run last in API3-Flow; restart the backend after the run" | ISTQB CTFL: test independence / preconditions |
| BVA-07 | INCOMPLETE | Vague data "<1000-digit number>" | Digit `9` repeated exactly 1 000 times | Course: "exact data, never 'some value'" |
| ST-06 | INCOMPLETE | Setup "checks out" not executable | **added** `POST /api/cart` (product 4 × 1) + `POST /api/checkout {"total_amount": 6000000, "shipping_address": "QA"}` | api_specification.md §5 |
| SEC-09 | INCOMPLETE | Two requests in one DD row | Split → SEC-09a (`%27`), SEC-09b (`{X}%27`) | One DD row = one request |
| SEC-10 | INCOMPLETE | Two requests in one DD row | Split → SEC-10a (`0 OR id=X`), SEC-10b (`X; DROP TABLE users`) | — |

## Notes on some VALID rows
- **BVA-14** (leading zero) is record-only by design (Assumption A15, tester decision Q-G (a)); its Fail condition is explicit: `5xx` or a different user deleted.
- **ST-07** (re-register email) and the order part of **ST-06** are record-only (A13 / A10, Q-F / Q-E).
- **SEC-06** shares the endpoint with DP-12 but targets the caller's **own** id — a different threat (owning the id must not grant admin rights).
- **SCH-01** shares the DP-01 request but asserts properties DP-01 does not (no `password` / `token` / `stack`, `Content-Type`).
- The usual AI failure seen here was **redundancy across steps** (the same request produced once in Step 2 and again in Steps 3/4/5), not hallucinated expected results: every expected status is marked as an assumption.
