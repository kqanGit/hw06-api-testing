# API2 – `POST /api/cart` (FR-07, Pool B) · Analysis

> Skill `api-test-design`, Steps 1–5. Mỗi bước: AI draft → CHECKPOINT → bạn duyệt → viết "Step-by-step explanation" → thêm audit row vào `ai/audit-report.md`.

## 0. Spec quotes
Source: https://github.com/ttbhanh/eshop-sut (`api_specification.md`, `README.md` v2.0 – 2026-05-14).

| ID | Source | Verbatim |
|---|---|---|
| Q1 | api_specification.md (header) | "**Base URL:** `http://localhost:3000`" |
| Q2 | api_specification.md §4 | "*Yêu cầu Header: `Authorization: Bearer <token>`*" |
| Q3 | api_specification.md §4.2 | "**Endpoint:** `POST /api/cart`" · Body (JSON): `{"id": 1, "name": "Sản phẩm A", "price": 100000, "quantity": 2}` |
| Q4 | api_specification.md §4.1 | "**Endpoint:** `GET /api/cart`" (no response shape given) |
| Q5 | api_specification.md §3.1–3.2 | `GET /api/products`, `GET /api/products/:id` — the product catalogue (`id`, `name`, `price`, …) |
| Q6 | README FR-07 | "Thêm cùng một sản phẩm vào giỏ sẽ tăng số lượng, không tạo dòng mới." |
| Q7 | README FR-07 | Cart columns: "**Sản phẩm**, **Đơn giá**, **Số lượng** (có nút +/- để chỉnh), **Thành tiền**, **Thao tác**." |
| Q8 | README FR-06 | "Có ô nhập **Số lượng** (chỉ nhận số nguyên dương, tối thiểu là 1)." |
| Q9 | README FR-08 | "**Tổng tiền thanh toán** được tính tự động từ giỏ hàng và không cho phép người dùng chỉnh sửa trực tiếp." · "Backend phải tự tính lại tổng tiền; không chấp nhận giá trị `total_amount` do client gửi lên." |
| Q10 | README FR-08 | "Sau thanh toán thành công, giỏ hàng được xóa." |
| Q11 | README SEC-02 | "Các API có tính bảo mật phải yêu cầu JWT Token hợp lệ." |
| Q12 | README SEC-05 | "Truy vấn CSDL phải dùng Parameterized Query, không nối chuỗi trực tiếp." |
| Q13 | README SEC-04 | "Mọi dữ liệu từ user nhập vào khi hiển thị trên UI phải được escape đúng cách, không dùng `innerHTML` trực tiếp." |

Out of scope (UI-only parts of FR-07): column layout, +/- buttons, delete confirmation dialog, "Tiếp tục mua sắm", label "Tổng cộng", empty-cart illustration.

## Spec ambiguities & assumptions
*(AI draft; A3 and A11 decided by the tester at CHECKPOINT 1, 07/12/2026)*

| # | Spec nói / không nói gì | Draft assumption | Lý do / nguồn |
|---|---|---|---|
| A1 | No success status / response body for `POST /api/cart` | `2xx` (200 or 201) + JSON body; the real effect is checked through `GET /api/cart` | RFC 9110 §15.3; Q4 is the only way to observe the cart |
| A2 | No shape for `GET /api/cart` | JSON array (or object holding an array) of items, each with at least `id`, `name`, `price`, `quantity` | Q3 body fields + Q7 columns (Đơn giá, Số lượng) |
| A3 | Client sends `name` and `price` — does the server trust them? | **Assumption (asserted): the cart must hold the catalogue `name` and `price`.** A client value that differs from the catalogue is either ignored (the cart shows the catalogue value) or rejected with `400`; **Fail** if the cart stores the client value | Q9: total is computed by the backend, client may not change it; Q5 catalogue is the source of truth · tester decision (a) |
| A4 | Rule for `quantity` on the API | Integer ≥ 1 (FR-06 rule applied to the API); `0`, negative, decimal, string, `null` → `400` | Q8 is a UI rule; API counterpart assumed |
| A5 | No maximum `quantity` | No upper boundary; very large values tested as extremes only | Skill rule: do not invent boundaries |
| A6 | `id` that is not in the catalogue (never existed / deleted) | `400` or `404`, nothing added to the cart | Q5: a cart line refers to a product |
| A7 | Missing / invalid token | `401`, nothing added | Q2, Q11 (SEC-02); RFC 9110 §15.5.2 |
| A8 | Merge key for "cùng một sản phẩm" | Same `id` → one line, quantities added (Q6) | Q6 (spec fact for same id); same id with different name/price depends on A3 |
| A9 | Can an admin token use the cart? | Allowed (no rule restricts it) | Q2 asks only for a valid token |
| A10 | Body malformed (not JSON, array, `{}`, missing required field, wrong JSON type such as `"1"` for a number) | `400` with error/message, never `5xx` | RFC 9110 §15.5.1 (same rule as API1 A10) |
| A11 | Unknown extra fields (`user_id`, `foo`) | **Assumption: `400`**, nothing added to the cart | Not in the spec · tester decision (same rule as API1 A11b) |
| A13 | `name`/`price` missing or `name: ""` (Q-B) | **Kept as ambiguity — recorded only**; asserted: never `5xx`; if accepted, the cart line carries the catalogue name/price (A3) | Spec lists the fields but says nothing about required-ness · AI default, tester did not choose |
| A14 | Does the cart follow the user or the token? | **Assumption: follows the user** — a new login (new token) sees the same lines | A12; FR-07/FR-08 speak of the user's cart · accepted at CHECKPOINT 4 |
| A15 | Product deleted by an admin while it is in a cart | Adding it again → `400`/`404` (A6); what happens to the existing line is **recorded only** | Spec silent |
| A16 | Token of a user that an admin has deleted | `401` (or `403`), nothing added | SEC-02 "JWT Token hợp lệ" — a token of a non-existing user is not valid |
| A12 | Is the cart private per user? | Yes — each token sees only its own cart | "giỏ hàng" of the logged-in user (FR-07, FR-08 "đã đăng nhập") |

## 1. Inputs, state, outputs
| # | Variable | Kind | Type | Spec quote |
|---|---|---|---|---|
| V1 | `Authorization` | header | `Bearer <JWT>` | Q2, Q11 |
| V2 | `Content-Type` | header | `application/json` | Q3 "Body (JSON)" |
| V3 | Body as a whole | body | JSON object (missing / `{}` / array / not JSON) | Q3 |
| V4 | `id` | body | integer, product id from the catalogue | Q3 `"id": 1`, Q5 |
| V5 | `name` | body | string | Q3 `"name": "Sản phẩm A"` |
| V6 | `price` | body | number (VND) | Q3 `"price": 100000` |
| V7 | `quantity` | body | integer ≥ 1 (A4) | Q3 `"quantity": 2`, Q8 |
| V8 | Extra fields | body | any (`user_id`, `total`, …) | not in spec (A11) |
| S1 | Caller | state | anonymous / user / admin / invalid token | Q2, A9 |
| S2 | Caller's cart before the call | state | empty / has the same `id` / has another `id` | Q6 |
| S3 | Product `id` in the catalogue | state | exists / never existed / deleted by admin | Q5, A6 |
| S4 | Another user's cart | state | empty / has items | A12 |
| O1 | Status code | output | integer | A1, A7, A10 (assumptions) |
| O2 | Response body | output | JSON | A1 |
| O3 | `GET /api/cart` after the call | output (side effect) | lines with `id`, `name`, `price`, `quantity` | Q4, Q6, A2 |
| O4 | Other user's `GET /api/cart` | output (side effect) | unchanged | A12 |
| O5 | Error body | output | JSON with `error`/`message`, no stack trace / DB error | A10, Q12 |

## 2. Equivalence partitions
*(AI draft; CHECKPOINT 2 closed with "Tiếp tục sang bước 3", 07/12/2026)*. Equivalence views (Kaner & Bach): **S** specified · **P** equivalent paths (same processing expected) · **I** intuitive · **R** risk-based. Security classes for `Authorization` (garbage / tampered / `alg:none`), SQLi and mass assignment are left to Step 5; cart-state classes S2–S4 to Step 4.

| Partition # | Variable | Description / boundaries | Valid? | Equivalence view | Spec source |
|---|---|---|---|---|---|
| P1 | V1 `Authorization` | Valid token of a normal user | Valid | S | Q2, Q11 |
| P2 | V1 | Valid token of an admin | Valid | S, P (A9) | Q2, A9 |
| P3 | V1 | Header missing | Invalid → `401` | S | Q2, A7 |
| P4 | V2 `Content-Type` | `application/json` | Valid | S | Q3 |
| P5 | V2 | `text/plain` with the same JSON text | Invalid → `400` or `415` (A10) | I, R | A10 |
| P6 | V3 body | JSON object with the 4 fields | Valid | S | Q3 |
| P7 | V3 | No body | Invalid → `400` | S ("Body (JSON)") | A10 |
| P8 | V3 | `{}` | Invalid → `400` | P | A10 |
| P9 | V3 | JSON array `[{…}]` | Invalid → `400` | I | A10 |
| P10 | V3 | Malformed JSON `{"id":1,` | Invalid → `400` | I, R | A10 |
| P11 | V4 `id` | Integer id of a product in the catalogue (1–5 in seed) | Valid | S | Q3, Q5 |
| P12 | V4 | Positive integer not in the catalogue (`999999`) | Invalid → `400`/`404` | S, P | A6 |
| P13 | V4 | `0` | Invalid → `400`/`404` | I (no id 0) | A6 |
| P14 | V4 | Negative (`-1`) | Invalid → `400`/`404` | I | A6 |
| P15 | V4 | Wrong JSON type: string `"1"` | Invalid → `400` | P | A10 |
| P16 | V4 | Wrong JSON type: decimal `1.5` | Invalid → `400` | I | A10 |
| P17 | V4 | `null` | Invalid → `400` | I | A10 |
| P18 | V4 | Field missing | Invalid → `400` | S | A10 |
| P19 | V5 `name` | Equals the catalogue name of `id` | Valid | S | Q3, A3 |
| P20 | V5 | Differs from the catalogue name (`"Hàng giả"`) | Valid request, cart shows catalogue name — or `400` | R | A3 (a) |
| P21 | V5 | Wrong JSON type (`123`) | Invalid → `400` | P | A10 |
| P22 | V5 | Empty string `""` | ? — see question Q-B below | I | A3, A10 |
| P23 | V5 | Field missing | ? — see question Q-B | S | A3, A10 |
| P24 | V6 `price` | Equals the catalogue price of `id` | Valid | S | Q3, A3 |
| P25 | V6 | Lower than catalogue, > 0 (`1`) — price tampering | Cart shows catalogue price — or `400` | R | A3 (a), Q9 |
| P26 | V6 | Higher than catalogue (`999999999`) | Cart shows catalogue price — or `400` | P (same rule as P25), I | A3 (a) |
| P27 | V6 | `0` | Cart shows catalogue price — or `400` | R | A3 (a), FR-15 "giá > 0" |
| P28 | V6 | Negative (`-100000`) | Cart shows catalogue price — or `400` | R | A3 (a) |
| P29 | V6 | Wrong JSON type `"100000"` | Invalid → `400` | P | A10 |
| P30 | V6 | Field missing | ? — see question Q-B | S | A3, A10 |
| P31 | V7 `quantity` | Integer ≥ 1 (`2`) | Valid | S | Q3, Q8, A4 |
| P32 | V7 | `0` (below range) | Invalid → `400` | S | Q8, A4 |
| P33 | V7 | Negative (`-1`) — split from P32: could reduce an existing line | Invalid → `400` | R | A4 |
| P34 | V7 | Decimal `1.5` | Invalid → `400` | S ("số nguyên") | Q8, A4 |
| P35 | V7 | Wrong JSON type `"2"` | Invalid → `400` | P | A10 |
| P36 | V7 | `null` | Invalid → `400` | I | A10 |
| P37 | V7 | Field missing | Invalid → `400` | S | A10 |
| P38 | V8 extra field | Unknown field (`"foo": "bar"`) | Invalid → `400` | S (A11) | A11 |

Output partitions: **O-a** new line added · **O-b** quantity merged into an existing line (Q6) · **O-c** rejected, cart unchanged.

**Q-B (open at CHECKPOINT 2)** — under A3 (a) the server takes `name`/`price` from the catalogue; whether `name`/`price` may be left out (or `name: ""`) is not stated. The tester moved on without choosing, so the AI applied the **default: Assumption A13 — kept as ambiguity, recorded only** (DP-20, DP-21, DP-27 assert only "never `5xx`" and, if accepted, that the cart line has the catalogue name/price; no Pass/Fail on accept vs `400`). The tester can change this at the audit.

### Minimum set
Every case: fresh backend, caller's cart empty unless stated. Oracle = status + `GET /api/cart` with the same token. "Rejected" = `4xx` as stated **and** `GET /api/cart` unchanged.

| TC | Partitions tested | Inputs (body unless stated) | Expected |
|---|---|---|---|
| DP-01 | P1, P4, P6, P11, P19, P24, P31 · O-a | user · `{"id":1,"name":"iPhone 15 Pro Max","price":<catalogue>,"quantity":2}` | `2xx` (A1); cart = 1 line id 1, qty 2, catalogue name/price |
| DP-02 | P2 · O-a | admin · `{"id":3,…,"quantity":1}` | `2xx`; admin's cart = 1 line id 3 qty 1 (A9) |
| DP-03 | P31 · O-b | user, cart has id 1 qty 2 · add id 1 qty 3 | `2xx`; **one** line id 1 qty 5 (Q6) |
| DP-04 | P11 · O-a ×2 | user, cart has id 1 · add id 4 qty 1 | `2xx`; 2 lines (id 1, id 4) |
| DP-05 | P3 | no `Authorization` · valid body | `401` (A7) |
| DP-06 | P5 | `Content-Type: text/plain`, valid JSON text | `400` or `415`; rejected |
| DP-07 | P7 | no body | `400`; rejected |
| DP-08 | P8 | `{}` | `400`; rejected |
| DP-09 | P9 | `[{"id":1,…,"quantity":1}]` | `400`; rejected |
| DP-10 | P10 | `{"id":1,` | `400`; never `5xx`; rejected |
| DP-11 | P12 | id `999999` | `400`/`404`; rejected |
| DP-12 | P13 | id `0` | `400`/`404`; rejected |
| DP-13 | P14 | id `-1` | `400`/`404`; rejected |
| DP-14 | P15 | id `"1"` | `400`; rejected |
| DP-15 | P16 | id `1.5` | `400`; rejected |
| DP-16 | P17 | id `null` | `400`; rejected |
| DP-17 | P18 | no `id` | `400`; rejected |
| DP-18 | P20 | id 1, name `"Hàng giả"` | cart line name = catalogue name, or `400` |
| DP-19 | P21 | name `123` | `400`; rejected |
| DP-20 | P22 | name `""` | record (A13); never `5xx`; if accepted, catalogue name/price |
| DP-21 | P23 | no `name` | record (A13); never `5xx`; if accepted, catalogue name/price |
| DP-22 | P25 | id 1, price `1` | cart line price = catalogue price, or `400` |
| DP-23 | P26 | price `999999999` | catalogue price, or `400` |
| DP-24 | P27 | price `0` | catalogue price, or `400` |
| DP-25 | P28 | price `-100000` | catalogue price, or `400` |
| DP-26 | P29 | price `"100000"` | `400`; rejected |
| DP-27 | P30 | no `price` | record (A13); never `5xx`; if accepted, catalogue name/price |
| DP-28 | P32 | quantity `0` | `400`; rejected |
| DP-29 | P33 | cart has id 1 qty 2 · add id 1 quantity `-1` | `400`; line stays qty 2 |
| DP-30 | P34 | quantity `1.5` | `400`; rejected |
| DP-31 | P35 | quantity `"2"` | `400`; rejected |
| DP-32 | P36 | quantity `null` | `400`; rejected |
| DP-33 | P37 | no `quantity` | `400`; rejected |
| DP-34 | P38 | valid body + `"foo":"bar"` | `400` (A11); rejected |

## 3. Boundary values
*(AI draft; CHECKPOINT 3 closed with "Để sang Bước 4": the merge-overflow boundary moves to Step 4 as ST-07, 07/12/2026)*. Catalogue values used as test data were observed through `GET /api/products` on a fresh backend (black-box): ids 1–5; prices id 1 = 30 000 000, id 4 = 6 000 000, id 5 = 4 000 000.

| # | Partition tested | Boundary | Values (b−u / b / b+u / extremes) | Expected |
|---|---|---|---|---|
| b1 | V7 `quantity` (P31 / P32) | lower bound 1 (Q8 "tối thiểu là 1") | `0` (= DP-28) / **`1`** / `2` (= DP-01) | `1` → `2xx`, cart line qty 1 |
| b2 | V7 extremes (no upper bound, A5) | 32-bit int limit | **`2147483647`**, **`2147483648`** | never `5xx`; `400`, or `2xx` with the cart line qty exactly equal to the value sent (no overflow / rounding) |
| b3 | V4 `id` (P11 / P12) | catalogue range 1…5 observed via `GET /api/products` (data boundary, not a spec number) | `0` (= DP-12) / `1` (= DP-01) · **`5`** / **`6`** | `5` → `2xx`, line id 5; `6` → `400`/`404`, cart unchanged |
| b4 | V4 extreme | beyond 32-bit int | **`2147483648`** | `400`/`404`; never `5xx`; cart unchanged |
| b5 | V6 `price` vs catalogue (P24 / P25 / P26), id 4 = 6 000 000 | equality with the catalogue price (A3 a) | **`5999999`** / `6000000` (valid, like DP-01) / **`6000001`** | `5999999`, `6000001` → cart line price = 6 000 000, or `400`; Fail if 5 999 999 / 6 000 001 is stored |
| b6 | V5 `name` extreme (no length rule for the cart) | — | **10 000-char string** | never `5xx`; cart line name = catalogue name, or `400` |
| b7 | V7 merge sum (O-b) | sum of an existing line + new quantity | cart has id 5 qty `1` + add qty `1` → `2` | `2xx`; one line id 5 qty 2 (smallest merge, Q6) |

New BVA cases (values already covered by DP cases are not repeated): **BVA-01** qty 1 · **BVA-02** qty 2147483647 · **BVA-03** qty 2147483648 · **BVA-04** id 5 · **BVA-05** id 6 · **BVA-06** id 2147483648 · **BVA-07** price 5999999 · **BVA-08** price 6000001 · **BVA-09** name 10 000 chars · **BVA-10** merge 1 + 1.

Not boundaries (no order / no limit in the spec): `name` content, `Content-Type`, body shape — covered by best representatives in Step 2.

## 4. State model
*(AI draft; CHECKPOINT 4 closed with "Ổn, sang Bước 5": A14, A15, A16 accepted, 07/12/2026)*. `POST /api/cart` **changes state** (the caller's cart). The spec has no API to remove a line or change a quantity directly; the cart is emptied only by a successful checkout (Q10). Observed through `GET /api/cart` (Q4).

**States of the caller's cart:** C0 empty · C1 one line · C2 several lines. Secondary state: product exists / deleted (S3), caller exists / deleted (S1), other users' carts (S4).

| # | Current state | Event (API call + actor) | Next state | Allowed? | Spec source |
|---|---|---|---|---|---|
| T1 | C0 | user `POST /api/cart` valid, new id | C1 | Yes | Q3 |
| T2 | C1 | same user, valid, **same id** | C1, quantity summed | Yes | Q6 |
| T3 | C1 | same user, valid, other id | C2 | Yes | Q3 |
| T4 | C2 | same user, valid, id already in one of the lines | C2, only that line summed | Yes | Q6 |
| T5 | C0 / C1 / C2 | same user, invalid request (Step 2 invalid classes) | unchanged | No — rejected | A4, A10 |
| T6 | C1 / C2 | same user `POST /api/checkout` succeeds | C0 | Yes | Q10 |
| T7 | C0 after T6 | same user `POST /api/cart` valid | C1 with only the new line (old lines do not come back) | Yes | Q10, Q3 |
| T8 | any (user A) | user B `POST /api/cart` | A's cart unchanged; B's cart C1 | Yes (isolation) | A12 |
| T9 | C1 | same user logs in again, new token, `GET /api/cart` | C1 (same lines) | Yes | A14 |
| T10 | C1 holding product X | admin deletes X, then user adds X again | rejected; existing line recorded only | No | A6, A15 |
| T11 | any | admin deletes the user, then old token `POST /api/cart` | rejected | No | A16, SEC-02 |
| T12 | C1, quantity 2147483647 | same user adds the same id, quantity 1 | never `5xx`; `400`, or quantity exactly 2147483648 (no wrap-around / negative) | — | Q6, A5 (moved from Step 3) |

Transitions T1–T5 are already exercised by DP-01, DP-03, DP-04 and DP-29 (0-switch coverage); the new ST cases cover the rest:

| TC | Transition | Setup → action | Expected |
|---|---|---|---|
| ST-01 | T4 | cart {id 1 ×2, id 4 ×1} → add id 4 ×2 | `2xx`; cart {id 1 ×2, id 4 ×3}; line id 1 untouched |
| ST-02 | T6 → T7 | cart {id 1 ×1} → `POST /api/checkout` (precondition, Assumption `2xx`) → `GET /api/cart` → add id 2 ×1 | cart empty after checkout (Q10); then only {id 2 ×1} |
| ST-03 | T8 | user A adds id 1; register + log in temp user B; B `GET /api/cart`; B adds id 2; A `GET /api/cart` | B's cart starts empty; after B's add, A's cart is still only {id 1} (A12) |
| ST-04 | T9 | user adds id 3 ×1 → log in again → `GET /api/cart` with the new token | cart still {id 3 ×1} (A14) |
| ST-05 | T10 | admin creates "QA Cart Product" → user adds it (`2xx`) → admin deletes it → user adds it again | second add `400`/`404` (A6); existing line recorded only (A15) |
| ST-06 | T11 | register + log in temp user → admin deletes it → old token `POST /api/cart` | `401`/`403` (A16); nothing added |
| ST-07 | T12 | cart {id 5 ×2147483647} (via BVA-02 request) → add id 5 ×1 | never `5xx`; `400`, or quantity exactly 2147483648; Fail if negative / rounded |

Every ST case is a Flow request chain (order matters); the cart of `test@eshop.com` is emptied with a fresh backend start or by a checkout between cases.

## 5. Security & schema checklist
*(AI draft; CHECKPOINT 5 closed with "Giữ cả hai", 07/12/2026: the cart schema stays "array only"; SEC-08 kept — checkout / my-orders used only as setup and oracle)*

| Check | Applicable? | Trace | Note / case |
|---|---|---|---|
| No `Authorization` header | Yes | SEC-02 | DP-05 (Step 2) |
| Garbage token (`Bearer not.a.jwt`) | Yes | SEC-02 | SEC-01 |
| Token without `Bearer ` prefix | Yes | SEC-02 | SEC-02 |
| Payload tampered (`role:"admin"`), old signature kept | Yes | SEC-02 | SEC-03 — signature no longer matches → must be rejected |
| `alg: none` token | Yes | SEC-02 | SEC-04 |
| Expired token / token signed with another key | N/A | SEC-02 | Needs the server key or a long wait; not executable black-box |
| Token of a deleted user | Yes | SEC-02, A16 | ST-06 (Step 4) |
| Role escalation (user → admin endpoint) | N/A | SEC-03 | Not an admin endpoint; admin may use the cart (A9) |
| IDOR / acting on another user's cart via the body (`user_id`) | Yes | A11, A12 | SEC-05 |
| SQL injection in string inputs (`id` sent as a string, `name`) | Yes | SEC-05 | SEC-06, SEC-07 |
| Business-logic tampering: client price reaching the order total | Yes | FR-08 (Q9), A3 | SEC-08 (cross-API: cart → checkout → my orders) |
| Mass assignment of `role` / `password` | N/A | SEC-06 | Cart has no user fields; SEC-06 is the profile API |
| Sensitive data exposure (`password`, tokens, other users' data, stack traces) | Yes | SEC-01 (exposure), A10 | SCH-01, SCH-04, SCH-05 |
| Stored payload `<script>` in `name` | Record only | SEC-04 (UI) | SEC-09: assert A3 (catalogue name); the raw value is only recorded |
| Plain-text password storage, OTP | N/A | SEC-01, SEC-07 | Not reachable from this endpoint |

### Security cases
| TC | Request | Expected |
|---|---|---|
| SEC-01 | `Authorization: Bearer not.a.jwt` · valid body | `401` (A7); cart of `test@eshop.com` unchanged |
| SEC-02 | `Authorization: <user token>` (no `Bearer `) | `401` |
| SEC-03 | user token with payload `role:"admin"`, original signature | `401` |
| SEC-04 | user token re-encoded with header `alg:"none"`, no signature | `401` |
| SEC-05 | user token · valid body + `"user_id": <adminId>` | `400` (A11); admin's cart unchanged (checked with the admin token); user's cart unchanged |
| SEC-06 | `{"id":"1' OR '1'='1","name":…,"price":…,"quantity":1}` | `400` (A10 wrong type); never `5xx`; no DB error text; cart unchanged |
| SEC-07 | id 1, `"name":"' OR 1=1--"` | never `5xx`; no DB error text; cart line name = catalogue name, or `400` (A3) |
| SEC-08 | add id 4 ×1 with `"price":1` → `POST /api/checkout` `{"total_amount":1,"shipping_address":"QA"}` → `GET /api/orders/my-orders` | newest order total = 6 000 000 (catalogue price × 1), never 1 (Q9). Assumption: the order list exposes `total_amount` |
| SEC-09 | id 1, `"name":"<script>alert(1)</script>"` | cart line name = catalogue name (A3); if the raw string is stored, record it for the UI test (SEC-04) |

### Response JSON Schemas
`POST /api/cart` success — body not defined (A1): assert only `Content-Type: application/json` and no forbidden content.

`GET /api/cart` (A2) — array of lines:
```json
{
  "type": "array",
  "items": {
    "type": "object",
    "required": ["id", "name", "price", "quantity"],
    "properties": {
      "id": { "type": "integer" },
      "name": { "type": "string", "minLength": 1 },
      "price": { "type": "number", "exclusiveMinimum": 0 },
      "quantity": { "type": "integer", "minimum": 1 }
    }
  }
}
```
Extra item properties are allowed (the spec lists no cart shape); forbidden anywhere in the body: `password`, `token`, another user's email.

Error response (`4xx`) — same as API1:
```json
{ "type": "object", "anyOf": [ { "required": ["error"] }, { "required": ["message"] } ] }
```
plus `Content-Type: application/json`, no stack trace, no HTML page, no DB error text.

### Schema cases
| TC | Request | Expected |
|---|---|---|
| SCH-01 | valid add (as DP-01) — inspect the `POST` response | `Content-Type` JSON; body has no `password` / `token` |
| SCH-02 | after a valid add, `GET /api/cart` | matches the cart schema above |
| SCH-03 | fresh user (temp), `GET /api/cart` | `200` + `[]` (empty cart is an empty array, A2) |
| SCH-04 | quantity `0` (as DP-28) — inspect the error | error schema; JSON; no stack trace / DB text |
| SCH-05 | no token (as DP-05) — inspect the error | error schema; JSON |
| SCH-06 | merge id 1: 2 + 3 (as DP-03) | `quantity` is the **integer** `5` — not the string `"23"` or `"5"` |
| SCH-07 | add id 5 (`Bàn phím cơ Keychron Q1`) | cart line name equals the catalogue name byte-for-byte (UTF-8 round trip) |

