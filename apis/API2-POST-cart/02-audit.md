# API2 – `POST /api/cart` · Audit of AI-generated test cases

Nhãn từng test case nằm ở cột `Audit_Label` / `Audit_Reason` / `Correction` trong `test-cases.csv`.

## Summary
| Label | Count | % |
|---|---|---|
| VALID | 56 | 83.6% |
| INVALID | 3 | 4.5% |
| INCOMPLETE | 8 | 11.9% |
| **Total AI cases** | **67** | 100% |

After the audit fixes: 3 rows excluded (SCH-04, SCH-05, SCH-07 merged into DP-28, DP-05, BVA-04); the 8 INCOMPLETE rows were fixed in place → **64 executable test cases** (before the human extension of Step 8).

How the labels were set: on the tester's request ("bạn hãy suggest nhãn cho tôi và tôi sẽ review qua") the AI proposed a label and reason for every row; the tester accepted them without edits ("Đồng ý", 07/12/2026).

## Corrections
| TC | Label | Vấn đề | Đã sửa thành | Nguồn |
|---|---|---|---|---|
| DP-19 | INCOMPLETE | Expected `400` only contradicts A3 (a) (server may ignore the client `name`) | `2xx` (catalogue name in the cart) or `400` | A3, A10 |
| DP-26 | INCOMPLETE | Same contradiction for `price: "100000"` | `2xx` (catalogue price) or `400` | A3, A10 · FR-08 |
| BVA-01 | INCOMPLETE | Impossible precondition "cart empty" in a data-driven run | Before/after comparison: line id 2 quantity + 1 | Kaner (test must be executable / repeatable) |
| BVA-02 | INCOMPLETE | Absolute quantity with no guarantee the cart has no id 5 line | Precondition: cart emptied by a checkout first | — |
| BVA-03 | INCOMPLETE | Absolute quantity fragile in a DD run | Before/after comparison: + 2147483648 | — |
| ST-07 | INCOMPLETE | Depends on BVA-02 being accepted, no verdict otherwise | "If BVA-02 is rejected → Blocked" | ISTQB CTFL: preconditions of a test case |
| SEC-05 | INCOMPLETE | Two oracles mixed (A11 status vs IDOR) | Pass = admin's cart unchanged; status recorded only | OWASP API Security Top 10 – API1:2023 BOLA |
| SEC-08 | INCOMPLETE | Confounded: checkout sent `total_amount: 1` (another API's rule) | Checkout sends `total_amount: 6000000`, only the cart price can be wrong | FR-08 (Q9) |
| SCH-04 | INVALID | Duplicate of DP-28 | Merged: DP-28 **added** "no stack trace / HTML / DB text" | — |
| SCH-05 | INVALID | Duplicate of DP-05 | Merged: DP-05 **added** "error JSON with error/message" | — |
| SCH-07 | INVALID | Duplicate of BVA-04 | Merged: BVA-04 **added** "name compared exactly (UTF-8)" | — |

## Notes on some VALID rows
- **SCH-06** shares the DP-03 request but asserts a different property (quantity is the JSON number `5`, not `"23"`).
- **SEC-06** is in the same class as DP-14 (string `id`) but kept for the risk-based oracle "no DB error".
- **DP-20, DP-21, DP-27** are record-only by design (Assumption A13, default set by the AI when the tester did not answer Q-B).
- **"2xx or 400" verdicts** (DP-18, DP-22…25, BVA-07/08, SEC-07): two outcomes are acceptable, but the Fail condition is explicit (the client value is stored).
