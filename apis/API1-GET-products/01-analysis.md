# API1 – `GET /api/products` (FR-05, Pool A) · Analysis

> Skill `api-test-design`, Steps 1–5. Mỗi bước: AI draft → CHECKPOINT → bạn duyệt → viết "Step-by-step explanation" → thêm audit row vào `ai/audit-report.md`.

## 0. Spec quotes
Source: https://github.com/ttbhanh/eshop-sut (`api_specification.md`, `README.md` v2.0 – 2026-05-14).

| ID | Source | Verbatim |
|---|---|---|
| Q1 | api_specification.md (header) | "**Base URL:** `http://localhost:3000`" |
| Q2 | api_specification.md §3.1 | "**Endpoint:** `GET /api/products`" · "**Query string (Tùy chọn):** `?search=keyword` để tìm kiếm sản phẩm theo tên." |
| Q3 | api_specification.md §3.3 | Body of a product (admin add/edit): `name`, `price`, `description`, `imageUrl`, `category_id` |
| Q4 | api_specification.md §2, §4 | "*Lưu ý: Các API dưới đây yêu cầu truyền Token ở Header: `Authorization: Bearer <token>`*" (no such note in §3) |
| Q5 | README FR-05 | "Trang chủ hiển thị danh sách tất cả sản phẩm dạng lưới (grid)." |
| Q6 | README FR-05 | "Mỗi sản phẩm hiển thị: **Ảnh** (…), **Tên sản phẩm**, **Giá** (…)." |
| Q7 | README FR-05 | "Thanh tìm kiếm tìm theo tên sản phẩm. Từ khóa tìm kiếm phải được **hiển thị an toàn** (không render HTML)." |
| Q8 | README FR-05 | "Khi không có kết quả tìm kiếm phải hiển thị thông báo **empty state** phù hợp." |
| Q9 | README FR-12 | "**Tất cả** các API Admin (`/api/admin/*`) và các API có tính ảnh hưởng dữ liệu (`POST/PUT/DELETE /api/products`, …) đều phải yêu cầu: Token JWT hợp lệ, `role = 'admin'`" |
| Q10 | README FR-15 | "Tên sản phẩm: bắt buộc, tối đa 255 ký tự." · "Giá: bắt buộc, phải là số **dương** (> 0)." · "Danh mục: bắt buộc, phải chọn từ danh sách có sẵn." |
| Q11 | README SEC-05 | "Truy vấn CSDL phải dùng Parameterized Query, không nối chuỗi trực tiếp." |
| Q12 | README SEC-04 | "Mọi dữ liệu từ user nhập vào khi hiển thị trên UI phải được escape đúng cách, không dùng `innerHTML` trực tiếp." |

Out of scope (UI-only parts of FR-05): grid layout, image ratio/alt text, ₫ formatting, loading state, single `<h1>`.

## Spec ambiguities & assumptions
*(AI draft; A3, A4, A10 decided by the tester at CHECKPOINT 1, 07/12/2026)*

| # | Spec nói / không nói gì | Quyết định (Assumption) | Lý do / nguồn |
|---|---|---|---|
| A1 | No response status/body defined for `GET /api/products` | `200` + JSON array of products | REST convention (RFC 9110 §15.3.1); Q5 "danh sách" = a list |
| A2 | Item fields not defined for the list | Each item = `id` + the fields of Q3 | Q3 is the only product shape in the spec |
| A3 | "theo tên" — match type not stated (substring / prefix / exact), case sensitivity, Vietnamese diacritics | **Match type — Assumption: substring ("khớp một phần")**: the result is exactly the products whose name contains the keyword. **Case sensitivity and diacritics — kept as ambiguity, recorded only** (no Pass/Fail) | Q2, Q7 · tester decision (CHECKPOINT 1: all of A3 ambiguous → revised at CHECKPOINT 2: match type = substring, because otherwise the main search function is untestable) |
| A4 | `?search=` empty or whitespace-only — all products or none? | **Assumption: `200` + empty array `[]`** (an empty keyword matches no product) | Q2 · tester decision |
| A5 | No max length for the keyword | No boundary; long strings tested as best-of-breed only | Skill rule: do not invent boundaries |
| A6 | Are `%`, `_`, `'` matched literally? | Literal (a search for `%` returns only names containing `%`) | Risk-based (LIKE wildcards, SEC-05 Q11) |
| A7 | No-result case — FR-05 only describes the UI | `200` + empty array `[]` | Q8 is UI; API counterpart assumed |
| A8 | Result ordering not stated | Not asserted | — |
| A9 | Authentication for `GET /api/products` | Public: same result for anonymous / user / admin | Q4 note absent in §3; Q9 lists only POST/PUT/DELETE |
| A12 | Leading/trailing spaces around a keyword — trimmed or not? | **Kept as ambiguity — recorded only** (P25, DP-23) | Q2 · tester decision (CHECKPOINT 3) |
| A13 | Meaning of `+` in the query string | **Assumption: `+` = space** (application/x-www-form-urlencoded, WHATWG URL) | Added at Step 8 for EXT-03 |
| A10 | Behaviour on unexpected input (duplicated `?search=a&search=b`, array) not stated | **Assumption: `400`** with a clear error message; never 5xx or a leaked DB error | REST convention (RFC 9110 §15.5.1) · tester decision |

## 1. Inputs, state, outputs
*(AI draft – CHECKPOINT 1)*

| Variable | Kind | Type | Spec quote |
|---|---|---|---|
| V1 `search` – presence | query | absent / present | Q2 "(Tùy chọn)" |
| V2 `search` – value | query | string (URL-encoded) | Q2 "`?search=keyword` … theo tên" |
| V3 `Authorization` header | header | absent / any token | Q4, Q9 (not required → A9) |
| S1 Product catalogue (count, names) | state | set of products | Q5 "tất cả sản phẩm"; changes via `POST/PUT/DELETE /api/products` (Q9) |
| S2 Caller identity | state | anonymous / user / admin | Q9, A9 |
| O1 HTTP status | output | integer | not specified → A1 |
| O2 `Content-Type` | output | header | not specified → A1 |
| O3 Result set | output | all products (V1 absent) · products whose **name** matches V2 · empty | Q2, Q5, Q8 |
| O4 Item shape | output | `id`, `name` (string ≤ 255), `price` (number > 0), `description`, `imageUrl`, `category_id` | Q3, Q10 → A2 |
| O5 Error response | output | status + message, no DB error / stack trace | Q11 (risk-based) |

Not SUT inputs: `X-Student-Id` (HW06 requirement, ignored by the SUT).

## 2. Equivalence partitions
*(AI draft – CHECKPOINT 2)*

**Test data (observed black-box via `GET /api/products` and `GET /api/categories` after a fresh backend start, 07/12/2026):** 5 products — `iPhone 15 Pro Max`, `Samsung Galaxy S24 Ultra`, `MacBook Pro M3`, `Tai nghe AirPods Pro 2`, `Bàn phím cơ Keychron Q1`; 3 categories. Baseline B = the response of `GET /api/products` without parameters, taken in the same run.

**Note on A3 (revised at CHECKPOINT 2):** match type = substring → for keywords whose letters have the same case as in the names and no diacritic differences, the expected result is **exactly** the products whose name contains the keyword. Case and diacritics stay recorded-only (P7, P8).

| Partition # | Variable | Description / boundaries | Valid? | Equivalence view | Spec source |
|---|---|---|---|---|---|
| P1 | V1 | `search` absent → all products (= B) | Valid | Specified | Q2 "Tùy chọn", Q5 |
| P2 | V2 | Exact full name of one product (`MacBook Pro M3`) → exactly that product | Valid | Specified | Q2 "theo tên", A3 |
| P3 | V2 | Keyword matching no product (`xyzkhongtontai`) → `[]` | Valid | Specified (output partition O3 empty) | Q8, A7 |
| P4 | V2 | Empty string `?search=` → `[]` | Valid | Specified by tester decision | A4 |
| P5 | V2 | Whitespace only `?search=%20%20%20` → `[]` | Valid | Specified by tester decision | A4 |
| P6a | V2 | Beginning of one name (`MacBook`) → exactly `MacBook Pro M3` | Valid | Specified (A3 substring) | Q2, A3 |
| P6b | V2 | Middle/end part of one name (`Keychron`) → exactly `Bàn phím cơ Keychron Q1` | Valid | Specified (A3 substring) | Q2, A3 |
| P6c | V2 | Part shared by several names (`Pro`) → exactly `iPhone 15 Pro Max`, `MacBook Pro M3`, `Tai nghe AirPods Pro 2` | Valid | Specified (A3 substring; output partition "several results") | Q2, A3 |
| P7 | V2 | Same name, different case (`MACBOOK PRO M3`) — recorded only | Ambiguous | Intuitive | A3 |
| P8 | V2 | Vietnamese without diacritics (`Ban phim`) vs with (`Bàn phím`) — recorded only | Ambiguous | Intuitive | A3 |
| P9 | V2 | Numeric keyword (`15`) → exactly `iPhone 15 Pro Max` | Valid | Intuitive (wrong type: number in a text field) | Q2, A3 |
| P10 | V2 | LIKE wildcard `%` (`%25`) → `[]` (no name contains `%`) | Valid | Risk-based | A6, Q11 |
| P11 | V2 | LIKE wildcard `_` → `[]` | Valid | Risk-based | A6, Q11 |
| P12 | V2 | Single quote `'` (`%27`) → `200 []`, never 5xx / DB error | Valid | Risk-based | A6, Q11 |
| P13 | V2 | Double quote / backslash (`%22`, `%5C`) → `200 []` | Valid | Risk-based | A6 |
| P14 | V2 | URL-reserved characters sent encoded: `&` (`%26`), `#` (`%23`), `+` (`%2B`) → `200 []` (searched literally) | Valid | Risk-based (encoding) | A6 |
| P15 | V2 | HTML/script text `<script>alert(1)</script>` → `200 []`, `Content-Type: application/json` | Valid | Risk-based | Q7, Q12 (SEC-04 recorded only) |
| P16 | V2 | Very long keyword (10 000 chars) → `200 []`, never 5xx | Valid | Risk-based (best of breed) | A5 |
| P17 | V1/V2 | Duplicated parameter `?search=a&search=b` → `400` | Invalid | Specified by tester decision | A10 |
| P18 | V1/V2 | Array syntax `?search[]=Pro` → `400` | Invalid | Specified by tester decision | A10 |
| P19 | V1 | Unknown parameter (`?foo=bar`) → `400` (invalid format) | Invalid | Specified by tester decision | A11b |
| P20 | V1 | Wrong parameter case (`?Search=MacBook`) → unknown parameter → `400` | Invalid | Specified by tester decision | A11b |
| P21 | S2/V3 | Anonymous (no `Authorization`) → `200` | Valid | Specified | A9 |
| P22 | S2/V3 | User token → same result as anonymous | Valid | Specified | A9 |
| P23 | S2/V3 | Admin token → same result as anonymous | Valid | Specified | A9 |
| P24 | V3 | Garbage token (`Bearer not.a.jwt`) → still `200`, same result | Valid | Risk-based | A11a |
| P25 | V2 | Real keyword with leading/trailing spaces (`%20MacBook`, `MacBook%20`) — recorded only (trimming not specified) | Ambiguous | Intuitive | A12 (added at CHECKPOINT 3) |
| O-a | O1 | `200` (P1–P16, P21–P24) · `400` (P17–P20) · never `5xx` | — | Output partition | A1, A10, A11b |
| O-b | O3 | all (= B) · several products · exactly one product · empty `[]` | — | Output partition | Q2, Q5, Q8 |

New assumptions from this step:
- **A11a (confirmed by the tester, CHECKPOINT 2)** — The `Authorization` header, even an invalid one, is ignored by `GET /api/products`: same `200` result as anonymous. *Reason: the endpoint is public — §3 of the API spec has no token note (Q4) and FR-12 requires a token only for `POST/PUT/DELETE /api/products` (Q9); REST convention: authentication is not evaluated on public resources.* P24 kept as a test case (risk: the server tries to decode any token and fails).
- **A11b (decided by the tester, CHECKPOINT 2)** — Strict validation: a query parameter other than `search` (including `?Search=` with a different case, since parameter names are case-sensitive) is rejected with `400` + error message, never `5xx`. *Reason: the spec defines `search` as the only query parameter (Q2); consistent with A10 (malformed `search` → `400`). Note: many REST APIs ignore unknown parameters instead, so a failure here is reported as "violates assumption A11b", not as a spec violation.* (AI draft proposed "ignored → same result as no parameter"; changed by the tester.)

Deferred: SQL-injection payloads (`' OR '1'='1`, `UNION SELECT`) → Step 5 security; consistency after admin add/delete → Step 4; item fields/types → Step 5 schema.

**Multiple variables:** only one real input (`search`) plus caller identity. Caller identity is not expected to change the result (A9), so it is combined with valid `search` classes instead of tested against every keyword.

### Minimum set
Valid cases combine valid classes; each invalid case covers exactly one invalid class. "Record" = observation only, no Pass/Fail (A3).

| TC | Partitions tested | Inputs | Expected |
|---|---|---|---|
| DP-01 | P1, P21, O-b all | no `search`, anonymous | `200`, JSON array = B (5 products after fresh start) |
| DP-02 | P2, P22, O-b one | `?search=MacBook%20Pro%20M3`, user token | `200`, exactly [`MacBook Pro M3`] |
| DP-03 | P6a, P23 | `?search=MacBook`, admin token | `200`, exactly [`MacBook Pro M3`] |
| DP-04 | P3, P24, O-b empty | `?search=xyzkhongtontai`, garbage token | `200`, `[]` |
| DP-05 | P4 | `?search=` | `200`, `[]` |
| DP-06 | P5 | `?search=%20%20%20` | `200`, `[]` |
| DP-07 | P6c, O-b several | `?search=Pro` | `200`, exactly [`iPhone 15 Pro Max`, `MacBook Pro M3`, `Tai nghe AirPods Pro 2`] (any order, A8) |
| DP-08 | P7 | `?search=MACBOOK%20PRO%20M3` | `200`, JSON array — record |
| DP-09 | P8 | `?search=Ban%20phim` and `?search=B%C3%A0n%20ph%C3%ADm` | `200`, JSON array — record both |
| DP-10 | P9 | `?search=15` | `200`, exactly [`iPhone 15 Pro Max`] |
| DP-11 | P10 | `?search=%25` | `200`, `[]` |
| DP-12 | P11 | `?search=_` | `200`, `[]` |
| DP-13 | P12 | `?search=%27` | `200`, `[]`; body is JSON, no DB error text |
| DP-14 | P13 | `?search=%22` and `?search=%5C` | `200`, `[]` |
| DP-15 | P14 | `?search=%26`, `?search=%23`, `?search=%2B` | `200`, `[]` each |
| DP-16 | P15 | `?search=%3Cscript%3Ealert(1)%3C%2Fscript%3E` | `200`, `[]`, `Content-Type: application/json` |
| DP-17 | P16 | `?search=` + `a`×10 000 | `200`, `[]` |
| DP-18 | P19 (invalid) | `?foo=bar` | `400` + error message, no `5xx` |
| DP-19 | P20 (invalid) | `?Search=MacBook` | `400` + error message, no `5xx` |
| DP-20 | P17 (invalid) | `?search=MacBook&search=iPhone` | `400` + error message, no `5xx` |
| DP-21 | P18 (invalid) | `?search[]=Pro` | `400` + error message, no `5xx` |
| DP-22 | P6b | `?search=Keychron` | `200`, exactly [`Bàn phím cơ Keychron Q1`] |
| DP-23 | P25 | `?search=%20MacBook` and `?search=MacBook%20` | `200`, JSON array — record both (no verdict, A12) |

## 3. Boundary values
*(AI draft – CHECKPOINT 3)*

`search` is a string, so its only **ordered** dimension is its **length** (unit = 1 character). The spec gives no length limit for the keyword (A5), so no boundary is invented there. The boundaries used come from rules already decided:

- **b1 – empty vs non-empty keyword** (A4: empty → `[]`; non-empty → substring match, A3): lengths 0 / 1 / 2.
- **b2 – keyword length vs product-name length** (A3 substring: a keyword longer than a name cannot match it): `MacBook Pro M3` has 14 characters → lengths 13 / 14 / 15.
- **b3 – output count** (O-b: one vs several results): 1 / 2 / 3 results.
- **Extreme** – a keyword far beyond any realistic length (best of breed).

1-character keywords were chosen so that case sensitivity (still ambiguous, A3) cannot change the expected result: `Q` occurs only in `Bàn phím cơ Keychron Q1`, in upper case, and no name contains a lower-case `q`.

| ID | Partition tested | Value | Length / count | Expected |
|---|---|---|---|---|
| (= DP-05) | b1 − 1 · P4 | `?search=` | 0 | `200`, `[]` |
| BVA-01 | b1 · P6b | `?search=Q` | 1 | `200`, exactly [`Bàn phím cơ Keychron Q1`] |
| BVA-02 | b1 + 1 · P6b | `?search=Q1` | 2 | `200`, exactly [`Bàn phím cơ Keychron Q1`] |
| BVA-03 | b2 − 1 · P6a | `?search=MacBook%20Pro%20M` | 13 | `200`, exactly [`MacBook Pro M3`] |
| (= DP-02) | b2 · P2 | `?search=MacBook%20Pro%20M3` | 14 | `200`, exactly [`MacBook Pro M3`] |
| BVA-04 | b2 + 1 · P3 | `?search=MacBook%20Pro%20M3X` | 15 | `200`, `[]` |
| (= DP-02) | b3: 1 result | `?search=MacBook%20Pro%20M3` | 1 result | exactly 1 product |
| BVA-05 | b3: 2 results · P6c | `?search=Pro%20M` | 2 results | `200`, exactly [`iPhone 15 Pro Max`, `MacBook Pro M3`] |
| (= DP-07) | b3: 3 results · P6c | `?search=Pro` | 3 results | exactly 3 products |
| BVA-06 | Extreme · P16 | `?search=` + `a`×100 000 | 100 000 | Never `5xx`. Assumption: `200 []`, or a `4xx` saying the request is too long (e.g. `414`/`431`) |

Not applicable: `search` has no numeric range (as a value it is non-ordered → best representatives in Step 2); caller identity is a set (P21–P24), not ordered.

Class found while doing BVA: **leading/trailing spaces around a real keyword**. Tester decision at CHECKPOINT 3: (b) record only → added to Step 2 as P25 / DP-23 and to the ambiguities as A12.

## 4. State model
*(AI draft – CHECKPOINT 4)*

**State transitions: N/A — read-only endpoint.** `GET /api/products` does not change any state itself (Q2; `GET` is a *safe* method, RFC 9110 §9.2.1). Its output, however, depends on state S1 (the product catalogue), which other APIs change: `POST/PUT/DELETE /api/products` by an admin (spec §3.3, Q9). So instead of transitions, Step 4 checks **consistency**: after the catalogue changes, API1 must reflect the new state, and API1 itself must not change it.

| Current state of S1 | Event (API call + actor) | Next state of S1 | Observed through API1 | Spec source |
|---|---|---|---|---|
| Seed (B, 5 products) | `GET /api/products` (any caller), repeated | Seed (unchanged) | Same list each time | Q2, RFC 9110 §9.2.1 |
| Seed | `POST /api/products` (admin) adds `QA Product 07122026` | Seed + 1 | Product appears in the list and in a search | §3.3, Q9 |
| Seed + 1 | `PUT /api/products/:id` (admin) renames it to `QA Renamed 07122026` | Seed + 1 (renamed) | Old name no longer found, new name found | §3.3, Q9 |
| Seed + 1 | `DELETE /api/products/:id` (admin) | Seed | Product gone from list and search | §3.3, Q9 |

Test data: `QA Product 07122026` / `QA Renamed 07122026` (unique; `price` 100000, `category_id` 1, other fields from the §3.3 example). Unique names make the search result independent of the seed products.

| ID | Precondition | Steps | Expected |
|---|---|---|---|
| ST-01 | Fresh backend start | 1. `GET /api/products` → save as B. 2. Call `GET /api/products?search=Pro` 3 times. 3. `GET /api/products` again | Step 3 returns exactly B (searching does not change the catalogue) |
| ST-02 | Fresh backend start | `GET /api/products?search=Pro` twice | Both responses identical (idempotent read) |
| ST-03 | Admin token | 1. `POST /api/products` with `QA Product 07122026`. 2. `GET /api/products`. 3. `GET /api/products?search=QA%20Product%2007122026` | Step 2: B + the new product (6 items). Step 3: exactly [`QA Product 07122026`] |
| ST-04 | ST-03 done (product exists) | 1. `PUT /api/products/:id` → `QA Renamed 07122026`. 2. `?search=QA%20Product%2007122026`. 3. `?search=QA%20Renamed%2007122026` | Step 2: `[]`. Step 3: exactly [`QA Renamed 07122026`] |
| ST-05 | ST-04 done | 1. `DELETE /api/products/:id`. 2. `GET /api/products`. 3. `?search=QA%20Renamed%2007122026` | Step 2: exactly B again. Step 3: `[]` |

Notes:
- ST-03…ST-05 are a chain → Postman `Flow` folder, run in order. Cleanup: ST-05 deletes the product; restart the backend afterwards anyway.
- These cases depend on the admin product APIs working. If step 1 of ST-03/04/05 itself fails (not `2xx`), the case is **Blocked**, not a Fail of API1.

## 5. Security & schema checklist
*(AI draft – CHECKPOINT 5)*

### 5.1 Security checklist
| Check | Applicable? | Trace | Note |
|---|---|---|---|
| Missing / garbage / malformed / tampered / `alg:none` token | N/A as a security test | SEC-02 | Public endpoint (A9). Token handling is already tested as a domain class (P21–P24, A11a) |
| Normal user calling an admin function | N/A | SEC-03, FR-12 | `GET /api/products` is not an admin API (Q9) |
| IDOR | N/A | — | No per-user resource |
| **SQL injection in `search`** | **Applicable** | **SEC-05** | Only input of the API; see SEC-01…SEC-05 below |
| DB error / stack trace leaked to the client | Applicable | SEC-05 (risk), O5 | Checked in every SEC case + DP-13/DP-14 |
| Mass assignment | N/A | — | No body |
| Business-logic tampering | N/A | — | Nothing to tamper with |
| Sensitive data exposure in items | Applicable | A2 | Covered by the schema (no field outside the 6 of A2) |
| Script payload in `search` | Record only | SEC-04 (UI) | DP-16: API returns JSON; escaping is a UI concern (rule 4) |
| Time-based blind SQLi (`SLEEP`) | N/A | SEC-05 | Not a generic SQL feature; boolean and UNION probes are used instead |

**Oracle for every SQLi case (black-box):** if the keyword is handled as plain text (parameterized query, Q11), no product name contains the payload, so the response must be `200 []`. Any other result — products returned, a `5xx`, or an error text such as `SQL`, `syntax`, `sqlite` in the body — means the payload was executed or broke the query.

| ID | Payload in `search` (sent URL-encoded) | Expected |
|---|---|---|
| SEC-01 | `' OR '1'='1` | `200 []` (not B) · JSON · no DB error text |
| SEC-02 | `%' OR 1=1--` | `200 []` (not B) · no DB error text |
| SEC-03 | `MacBook' AND '1'='1` (boolean probe, true) | `200 []` (if injectable it would return `MacBook Pro M3`) |
| SEC-04 | `' UNION SELECT id, email, password, role, 1, 1 FROM users--` | `200 []` · no item contains `@` emails, `password` or `role` fields |
| SEC-05 | `'; DROP TABLE products;--` then `GET /api/products` | Search: `200 []` · afterwards the list is still exactly B. *Destructive if vulnerable → run last, restart the backend after* |

### 5.2 Schema
Expected item shape = A2 (`id` + the 5 fields of Q3) with FR-15 constraints (Q10). Extra fields are **not allowed** (`additionalProperties: false`) — this is how sensitive-data exposure is checked (to confirm at CHECKPOINT 5).

**Success (200) – JSON Schema**
```json
{
  "type": "array",
  "items": {
    "type": "object",
    "required": ["id", "name", "price", "description", "imageUrl", "category_id"],
    "additionalProperties": false,
    "properties": {
      "id":          { "type": "integer", "minimum": 1 },
      "name":        { "type": "string", "minLength": 1, "maxLength": 255 },
      "price":       { "type": "number", "exclusiveMinimum": 0 },
      "description": { "type": ["string", "null"] },
      "imageUrl":    { "type": ["string", "null"] },
      "category_id": { "type": "integer" }
    }
  }
}
```

**Error (400, A10/A11b) – JSON Schema (assumption)**
```json
{
  "type": "object",
  "anyOf": [ { "required": ["error"] }, { "required": ["message"] } ],
  "properties": { "error": { "type": "string" }, "message": { "type": "string" } }
}
```

| ID | Request | Expected |
|---|---|---|
| SCH-01 | `GET /api/products` | `200`, `Content-Type: application/json`, body matches the success schema |
| SCH-02 | `?search=Pro` | Non-empty result matches the success schema |
| SCH-03 | `?search=xyzkhongtontai` | Body is exactly `[]` (an array — not `null`, `{}` or text) with `Content-Type: application/json` |
| SCH-04 | `GET /api/products` + `GET /api/categories` | Every `category_id` exists in the category list (FR-15 "chọn từ danh sách có sẵn") |
| SCH-05 | `GET /api/products` | `id` values are unique |
| SCH-06 | `?search=Bàn phím` (`B%C3%A0n%20ph%C3%ADm`) | Vietnamese name returned correctly encoded in UTF-8 (`Bàn phím cơ Keychron Q1`) |
| SCH-07 | `?search=MacBook&search=iPhone` (DP-20 input) | `400` body matches the error schema, no stack trace |

Running total for API1 (before Step 6 dedup): DP 23 · BVA 6 · ST 5 · SEC 5 · SCH 7 = **46**.

**Step 6 dedup:** SCH-07 merged into DP-20/DP-21 (same input; the error-schema check became part of their expected result). DP-09 now covers only the keyword *without* diacritics (record only); the keyword *with* diacritics is SCH-06 (exact match + UTF-8). Final AI set: **45** test cases in `test-cases.csv`.

## Step-by-step explanation
<!-- Bản nháp do AI viết — hãy viết lại bằng lời của bạn (có thể bị hỏi khi vấn đáp). -->

**Bước 1 – Mô tả input, state, output.** Theo slide *Domain Testing – Use Case Equivalence Analysis*, trước khi phân vùng phải liệt kê đủ biến: không chỉ tham số người gọi nhập (`search` – có/không có và giá trị), mà cả biến trạng thái làm thay đổi kết quả (danh mục sản phẩm hiện có, ai đang gọi) và các output (status, Content-Type, tập kết quả, cấu trúc item, response lỗi). Mỗi biến được gắn với một câu trích từ `api_specification.md` hoặc SRS (Q1–Q12). Vì spec không định nghĩa response cho `GET /api/products`, mọi kết quả mong đợi về status/cấu trúc được ghi thành *Assumption* (A1–A10) thay vì coi là yêu cầu. Ở checkpoint, AI để mở 3 điểm; tôi quyết định: A3 (kiểu khớp tên, hoa thường, dấu) giữ là điểm mơ hồ và không assert; A4 `?search=` rỗng/khoảng trắng mong đợi `200 []`; A10 tham số lặp mong đợi `400`.

**Bước 2 – Phân vùng tương đương.** Áp dụng các guideline của slide *Domain Testing*: tham số `search` vừa có lớp "có/không có" (tham số tùy chọn), vừa được chia theo cách hệ thống xử lý giá trị — khớp tên đầy đủ, khớp phần đầu, khớp phần giữa, khớp nhiều tên, không khớp, rỗng, chỉ khoảng trắng — cùng các lớp sai kiểu và ký tự đặc biệt (risk-based, vì `%`, `_`, `'` có ý nghĩa riêng trong truy vấn CSDL). Output cũng được phân vùng (tất cả / nhiều / một / rỗng; `200` / `400`). Minimum set gộp các lớp hợp lệ (ví dụ ghép "người gọi" vào các case tìm kiếm) và tách mỗi lớp không hợp lệ thành một case riêng. Ở checkpoint: AI gộp "một phần tên" thành một lớp chỉ ghi nhận (P6); tôi hỏi lại và quyết định đổi A3 – kiểu khớp thành *substring*, tách P6 thành P6a/P6b/P6c có kết quả mong đợi chính xác. AI đề xuất tham số lạ bị bỏ qua; tôi quyết định trả `400` (A11b) để nhất quán với A10, và giữ P24 (token rác) theo A11a.

**Bước 3 – Phân tích giá trị biên.** `search` là chuỗi nên chiều có thứ tự duy nhất là độ dài (đơn vị 1 ký tự). Spec không giới hạn độ dài từ khóa nên không đặt biên ở đó (không tự bịa biên). Các biên lấy từ những quyết định đã có: b1 rỗng/không rỗng (A4, A3) → độ dài 0/1/2; b2 độ dài từ khóa so với tên sản phẩm (A3 substring) → 13/14/15 ký tự với `MacBook Pro M3`; b3 số kết quả trả về (phân vùng output) → 1/2/3; cộng một giá trị cực trị 100 000 ký tự (best of breed). Mỗi biên test b − u, b, b + u; giá trị trùng với case DP đã có thì chỉ tham chiếu lại. Ở checkpoint: AI phát hiện lớp "khoảng trắng đầu/cuối từ khóa" còn thiếu ở Bước 2; tôi quyết định chỉ ghi nhận (A12, P25, DP-23) và giữ BVA-02 (độ dài 2).

**Bước 4 – State model.** Theo ISTQB CTFL (state transition testing), trước hết xác định API có làm đổi trạng thái hay không. `GET /api/products` là phương thức *safe* (RFC 9110 §9.2.1) nên không có chuyển trạng thái: ghi "State transitions: N/A — read-only endpoint". Tuy nhiên kết quả của nó phụ thuộc trạng thái danh mục sản phẩm, vốn bị admin thay đổi qua `POST/PUT/DELETE /api/products` (§3.3, FR-12). Vì vậy tôi kiểm tính nhất quán: đọc không làm đổi dữ liệu (ST-01, ST-02) và danh sách phản ánh đúng sau khi thêm, đổi tên, xóa sản phẩm (ST-03…ST-05, chạy nối tiếp, tự dọn dữ liệu). Ở checkpoint tôi đồng ý với đề xuất của AI.

**Bước 5 – Security và schema.** Đi qua checklist bảo mật (SEC-01…SEC-07, OWASP API Security Top 10) và đánh dấu từng mục áp dụng / N/A kèm lý do. Với một API public, chỉ đọc, một tham số chuỗi, chỉ SQL injection (SEC-05) và lộ lỗi CSDL là áp dụng được. Oracle black-box: nếu từ khóa được xử lý như chuỗi thường thì không tên nào chứa payload, nên kết quả đúng là `200 []`; trả về sản phẩm, `5xx` hay thông báo lỗi SQL đều là dấu hiệu payload được thực thi. Schema được viết thành JSON Schema từ các trường ở §3.3 và ràng buộc FR-15. Ở checkpoint tôi quyết định giữ `additionalProperties: false` để phát hiện lộ dữ liệu (dựa trên giả định A2).
