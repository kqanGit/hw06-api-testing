# API1 – `GET /api/products` · Audit of AI-generated test cases

Nhãn từng test case nằm ở cột `Audit_Label` / `Audit_Reason` / `Correction` trong `test-cases.csv`.

## Summary
| Label | Count | % |
|---|---|---|
| VALID | 32 | 71.1% |
| INVALID | 1 | 2.2% |
| INCOMPLETE | 12 | 26.7% |
| **Total AI cases** | **45** | 100% |

After the audit fixes: 1 row excluded (SCH-03), 3 rows replaced by 7 split rows (DP-14, DP-15, DP-23), 1 row added (DP-24) → **49 executable test cases** (before the human extension of Step 8).

How the labels were set: the tester first asked the AI to mark everything VALID; the AI advised against it, and on the tester's request proposed a label and reason for every row; the tester accepted the proposal without edits ("đồng ý", 07/12/2026).

## Corrections
See the table "Not VALID (13)" below (problem, source, correction) and the `Correction` column of `test-cases.csv`.

## AI self-flags (to help the review — not labels)
Raised by the AI at the start of Step 7. The tester decides every label; a flag is only a pointer to check.

| TC | Flag | Detail |
|---|---|---|
| DP-04 | Two classes combined, one risk-based | Combines "no match" (P3) with "garbage token" (P24). If it fails, the cause is not obvious (Kaner: *makes failures obvious*) |
| DP-08, DP-09, DP-23 | Record-only → cannot fail | Expected content is not asserted (A3, A12). Keep for documentation, or treat as INCOMPLETE/INVALID by Kaner's "reasonable chance of catching an error" |
| DP-14, DP-15, DP-23 | Several requests in one TC | One TC = one objective; each value becomes a separate data row (-a, -b, -c). Consider splitting into separate IDs |
| DP-17 vs BVA-06 | Possible redundancy | Both long keywords (10 000 vs 100 000 chars) with similar expectations |
| DP-21 | Executability | `[]` in the query must be sent encoded (`search%5B%5D=Pro`) or Postman/Newman may alter it |
| DP-18, DP-19 | Assumption-only oracle | Expected 400 rests only on A11b; a failure is "violates assumption", not "violates spec" |
| DP-01 | Hard-coded seed count | "5 seed products" holds only after a fresh backend start (precondition stated) |
| BVA-02 | Near-duplicate of BVA-01 | Kept by tester decision at CHECKPOINT 3 |
| BVA-06 | Fuzzy verdict | Expected allows 200 *or* 414/431; only "never 5xx" is strict (common mistake: *fuzzy verdict*) |
| ST-03…ST-05 | Not self-standing | Chain depends on the previous TC and on admin product APIs; expected POST/PUT/DELETE `2xx` is itself an assumption (spec defines no response) |
| SEC-04 | Payload built on an assumption | `UNION SELECT` with 6 columns assumes the item shape of A2; with a wrong column count an injectable query would error instead (still caught by "never 5xx / no DB error") |
| SEC-05 | Destructive, ordering | Must run last; self-cleaning only through a backend restart |
| SCH-02 vs SCH-01 | Possible redundancy | Same schema on a subset of the same data |
| SCH-03 vs DP-04 | Possible redundancy | Same keyword; SCH-03 adds the exact `[]` type and Content-Type check |
| SCH-05 | Weak trace | Unique ids is intuitive, not stated in the spec (trace "FR-05 · A2") |
| All | Assumption A1 | Every `200` rests on A1 (spec defines no response); already marked in Expected_Status |

## Labels (AI proposal, accepted by the tester on 07/12/2026)
Requested by the tester ("Đề xuất nhãn"), accepted with "đồng ý" without edits. Written into `test-cases.csv`.

### Not VALID (13)
| TC | Proposed | Reason (source) | Proposed correction |
|---|---|---|---|
| DP-04 | INCOMPLETE | Combines a normal class (no match, P3) with a risk-based one (garbage token, P24): a failure would not point to one cause (Kaner: *makes failures obvious*) | Auth → `none`. Move P24 to a new row **DP-24**: `GET /api/products` with garbage token → `200`, = B. Also take over the checks of SCH-03 (exact `[]`, Content-Type) |
| DP-08 | INCOMPLETE | No checkable expected result (anatomy rule: *explicit, checkable expected result*) | Assert `200`, JSON array, never 5xx; content still recorded only (A3) |
| DP-09 | INCOMPLETE | Same as DP-08 | Same as DP-08 |
| DP-14 | INCOMPLETE | Two requests in one TC (one TC = one objective) | Split into **DP-14a** `%22`, **DP-14b** `%5C` |
| DP-15 | INCOMPLETE | Three requests in one TC | Split into **DP-15a** `%26`, **DP-15b** `%23`, **DP-15c** `%2B` |
| DP-21 | INCOMPLETE | Not executable as written: raw `[]` in the URL may be changed by Postman/Newman (RFC 3986 §3.4 reserved characters) | Endpoint → `/api/products?search%5B%5D=Pro` |
| DP-23 | INCOMPLETE | Two requests in one TC and no checkable expected result | Split into **DP-23a** `%20MacBook`, **DP-23b** `MacBook%20`; assert `200`, JSON array, never 5xx; content recorded only (A12) |
| BVA-06 | INCOMPLETE | Fuzzy verdict: "200 or 414/431" (common mistake: *fuzzy verdict*) | Pass = (`200` and body `[]`) or `414` or `431`. Fail = any `5xx`, or `200` with a non-empty body |
| ST-03 | INCOMPLETE | Expected `2xx` of `POST /api/products` is not in the spec; saved variable not named | Mark "Assumption: 2xx (spec defines no response)"; save the new id as `qaProductId`; admin token from `00-Setup` |
| ST-04 | INCOMPLETE | Same as ST-03 for `PUT` | Same; uses `qaProductId` |
| ST-05 | INCOMPLETE | Same as ST-03 for `DELETE` | Same; uses `qaProductId` |
| SCH-05 | INCOMPLETE | Weak trace "FR-05 · A2" | Trace → "A2 – `id` is the product identifier (§3.2 `GET /api/products/:id`)" |
| SCH-03 | INVALID | After the DP-04 fix it has the same input and purpose as DP-04 (Kaner: *not redundant*) | Merged into DP-04; not executed |

### VALID (32)
| TC | Reason |
|---|---|
| DP-01 | P1 + P21; seed count valid because the precondition is a fresh backend start |
| DP-02, DP-03, DP-07, DP-10, DP-22 | Exact results follow from A3 (substring) with keywords whose case/diacritics match the names |
| DP-05, DP-06 | Follow tester decision A4 |
| DP-11, DP-12, DP-13 | Risk-based classes with a clear oracle (`[]`, no DB error), A6 |
| DP-16 | JSON check is assertable; SEC-04 correctly recorded only (rule 4) |
| DP-17 | Not redundant with BVA-06: 10 000 chars is below common URL limits, so it must be `200 []` |
| DP-18, DP-19, DP-20 | One invalid class each (minimum-set rule); assumptions A10/A11b marked |
| BVA-01…BVA-05 | Boundaries b1, b2, b3 traced to A3/A4/O-b; b − u, b, b + u |
| ST-01, ST-02 | Safe/idempotent read (RFC 9110 §9.2.1), self-standing |
| SEC-01…SEC-05 | SEC-05 black-box oracle (`[]`, never 5xx, no DB text); SEC-04 column count rests on A2 but an error would still be caught |
| SCH-01, SCH-04, SCH-06 | Traced to A2/FR-15 and §5.2 schema |
| SCH-02 | Not redundant with SCH-01: the filtered response may be produced by a different path (equivalence view *equivalent paths*) |
