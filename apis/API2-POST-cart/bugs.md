# API2 – `POST /api/cart` · Bugs

| Bug | Title | Severity | Linked TC | GitHub Issue |
|---|---|---|---|---|
| BUG-API2-01 | `quantity` is not validated (0, negative, decimal, string, null, missing) — a duplicate key drives the total to −3 | High | DP-28…33, EXT-04, EXT-05 | [kqanGit/eshop-sut#196](https://github.com/kqanGit/eshop-sut/issues/196) |
| BUG-API2-02 | Product `id` is not validated — unknown, wrong-type and deleted products are added | Medium | DP-11…17, BVA-05, BVA-06, SEC-06, ST-05 | [kqanGit/eshop-sut#197](https://github.com/kqanGit/eshop-sut/issues/197) |
| BUG-API2-03 | The request body is not validated (wrong Content-Type, no body, `{}`, array, unknown field) | Medium | DP-06…09, DP-34 | [kqanGit/eshop-sut#198](https://github.com/kqanGit/eshop-sut/issues/198) |
| BUG-API2-04 | Client-supplied `name` / `price` are stored in the cart instead of the catalogue values | High | DP-18…27, BVA-07…09, SEC-07, SEC-09, EXT-01 | [kqanGit/eshop-sut#199](https://github.com/kqanGit/eshop-sut/issues/199) |
| BUG-API2-05 | Adding the same product again creates a new line instead of increasing the quantity | Medium | DP-03, SCH-06, BVA-10, ST-01, ST-07, EXT-02, EXT-03 | [kqanGit/eshop-sut#200](https://github.com/kqanGit/eshop-sut/issues/200) |
| BUG-API2-06 | The cart is not emptied after a successful checkout | Medium | ST-02 | [kqanGit/eshop-sut#162](https://github.com/kqanGit/eshop-sut/issues/162) (existing — not re-filed; also #36, #151) |
| BUG-API2-07 | The token of a deleted user can still add to a cart | High | ST-06 | [kqanGit/eshop-sut#188](https://github.com/kqanGit/eshop-sut/issues/188) (existing — not re-filed; same cause as BUG-API3-06) |
| BUG-API2-08 | Malformed JSON returns an HTML `400` page with a stack trace and the server's local path | Medium | DP-10 | [kqanGit/eshop-sut#201](https://github.com/kqanGit/eshop-sut/issues/201) |

Common environment: Windows 11, Node v24.9.0, Newman 6.2.3, backend `http://localhost:3000` freshly started (seed catalogue: id 1 iPhone 15 Pro Max 30 000 000 · 2 Samsung Galaxy S24 Ultra 28 000 000 · 3 MacBook Pro M3 45 000 000 · 4 Tai nghe AirPods Pro 2 6 000 000 · 5 Bàn phím cơ Keychron Q1 4 000 000), run 3 on 07/12/2026, header `X-Student-Id: 23120337` on every request, `Content-Type: application/json` unless stated, `Authorization: Bearer <user token>` (redacted). The cart is observed with `GET /api/cart` (same token). Evidence: `reports/newman/API2-DD.html`, `reports/newman/API2-Flow.html` (+ `.json`), `screenshots/API2/`. Verdicts decided by the tester at CHECKPOINT 8 (08/12/2026). Root causes come from **source inspection** (`backend/server.js`), read only after the failures were confirmed.

## BUG-API2-01 — [API2][FR-07] `quantity` is not validated
- Linked TC: TC-API2-DP-28, DP-29, DP-30, DP-31, DP-32, DP-33, EXT-04, EXT-05 · Severity: High (cart total / order amount can be made wrong)
- Steps to reproduce: `POST /api/cart` with `{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": Q}` for Q = `0`, `-1`, `1.5`, `"2"`, `null`, `"abc"`, and with `quantity` missing; then the raw body `{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":1,"quantity":-5}` on a cart that already holds product 1 × 2.
- Expected: `400`, cart unchanged — Assumption A4 (FR-06 "chỉ nhận số nguyên dương, tối thiểu là 1" applied to the API).
- Actual: every request `200 {"message":"Added to cart"}`; the cart stores the value as sent (`0`, `-1`, `1.5`, `"2"`, `null`, `"abc"`, or no quantity). With the duplicate key the total quantity of product 1 becomes **−3**.
- Root cause (source inspection): `userCarts[userId].push(req.body)` — the body is stored verbatim with no validation.
- GitHub Issue: [kqanGit/eshop-sut#196](https://github.com/kqanGit/eshop-sut/issues/196)

## BUG-API2-02 — [API2][FR-07] Product `id` is not validated
- Linked TC: TC-API2-DP-11…17, BVA-05, BVA-06, SEC-06, ST-05 · Severity: Medium
- Steps to reproduce: `POST /api/cart` with `id` = `999999`, `6` (catalogue max 5 + 1), `0`, `-1`, `2147483648`, `"1"`, `1.5`, `null`, `"1' OR '1'='1"`, missing; and the id of a product an admin has just deleted (`DELETE /api/products/:id`).
- Expected: `400` or `404`, nothing added — Assumption A6 (a cart line refers to a catalogue product, `GET /api/products/:id`); A10 for wrong types.
- Actual: `200 {"message":"Added to cart"}`; a line with that id (e.g. `999999` / `"Ghost"` / `100000`) appears in `GET /api/cart`. No DB error — the cart is never checked against the database.
- Root cause (source inspection): same `push(req.body)`, no lookup of the product.
- GitHub Issue: [kqanGit/eshop-sut#197](https://github.com/kqanGit/eshop-sut/issues/197)

## BUG-API2-03 — [API2][FR-07] The request body is not validated
- Linked TC: TC-API2-DP-06, DP-07, DP-08, DP-09, DP-34 · Severity: Medium
- Steps to reproduce: `POST /api/cart` with (a) the valid JSON sent as `Content-Type: text/plain`; (b) no body; (c) `{}`; (d) `[{"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 1}]`; (e) a valid body plus `"foo": "bar"`.
- Expected: `400` (`415` allowed for (a)), cart unchanged — Assumptions A10, A11 (tester decision: unknown field → `400`).
- Actual: `200 {"message":"Added to cart"}` for all five, and `GET /api/cart` is no longer the same (an extra entry is stored each time).
- Root cause (source inspection): `push(req.body)` whatever its shape.
- GitHub Issue: [kqanGit/eshop-sut#198](https://github.com/kqanGit/eshop-sut/issues/198)

## BUG-API2-04 — [API2][FR-08] Client-supplied `name` / `price` are stored in the cart
- Linked TC: TC-API2-DP-18…27, BVA-07, BVA-08, BVA-09, SEC-07, SEC-09, EXT-01 · Severity: High (price tampering)
- Steps to reproduce: `POST /api/cart {"id": 1, "name": "iPhone 15 Pro Max", "price": 1, "quantity": 1}` → `GET /api/cart`. Also `price` = `999999999`, `0`, `-100000`, `"100000"`, missing, `5999999`/`6000001` for product 4; `name` = `"Hàng giả"`, `123`, `""`, missing, `"' OR 1=1--"`, `"<script>alert(1)</script>"`, 10 000 × `a`.
- Expected: the cart line carries the catalogue `price` (30 000 000) and `name` (iPhone 15 Pro Max), or the request is rejected with `400` — Assumption A3 (a), tester decision; README FR-08 "Tổng tiền thanh toán được tính tự động từ giỏ hàng và không cho phép người dùng chỉnh sửa trực tiếp".
- Actual: `200`; the cart stores the client values (e.g. `price: 1`, `name: "<script>alert(1)</script>"`). On a merge (EXT-01) a second line with `price: 1` is added.
- Note: in this run the order total was not affected (SEC-08 passed) because checkout uses the `total_amount` the client sends — the cart price is shown to the user but not used by checkout.
- Root cause (source inspection): `push(req.body)` stores `name`/`price` as sent; the catalogue is never read.
- GitHub Issue: [kqanGit/eshop-sut#199](https://github.com/kqanGit/eshop-sut/issues/199)

## BUG-API2-05 — [API2][FR-07] Adding the same product again creates a new line
- Linked TC: TC-API2-DP-03, SCH-06, BVA-10, ST-01, ST-07, EXT-02, EXT-03 · Severity: Medium
- Preconditions: a fresh user whose cart holds product 1 × 2.
- Steps to reproduce: `POST /api/cart {"id": 1, "name": "iPhone 15 Pro Max", "price": 30000000, "quantity": 3}` → `GET /api/cart`.
- Expected: one line for product 1 with quantity 5 — README FR-07 "Thêm cùng một sản phẩm vào giỏ sẽ tăng số lượng, không tạo dòng mới."
- Actual: `200`; the cart has **two** lines for product 1 (× 2 and × 3). The same with 1 + 1, with several products (ST-01), past 2 147 483 647 (ST-07), with `"id": "1"` (EXT-02) and `"quantity": "3"` (EXT-03).
- Root cause (source inspection): `push` always appends; there is no merge by `id`.
- GitHub Issue: [kqanGit/eshop-sut#200](https://github.com/kqanGit/eshop-sut/issues/200)

## BUG-API2-06 — [API2][FR-08] The cart is not emptied after checkout
- Linked TC: TC-API2-ST-02 · Severity: Medium
- Steps: add product 1 → `POST /api/checkout {"total_amount": 30000000, "shipping_address": "QA"}` → `200 {"message":"Checkout successful","orderId":1}` → `GET /api/cart` still holds the line. Expected (README FR-08): "Sau thanh toán thành công, giỏ hàng được xóa."
- Root cause (source inspection): the checkout handler inserts the order and never resets `userCarts[userId]`.
- GitHub Issue: [kqanGit/eshop-sut#162](https://github.com/kqanGit/eshop-sut/issues/162) — already reported by the group (also #36, #151); not re-filed, TC linked here.

## BUG-API2-07 — [API2][SEC-02] The token of a deleted user can still add to a cart
- Linked TC: TC-API2-ST-06 · Severity: High
- Steps: register + log in user T (token kept) → admin `DELETE /api/admin/users/<T>` → `POST /api/cart` with T's token → `200 {"message":"Added to cart"}`. Expected `401`/`403` (Assumption A16; SEC-02 "JWT Token hợp lệ").
- Root cause (source inspection): `authenticateToken` only verifies the signature, never that the user still exists.
- GitHub Issue: [kqanGit/eshop-sut#188](https://github.com/kqanGit/eshop-sut/issues/188) — existing issue (Quang); same root cause as BUG-API3-06; not re-filed.

## BUG-API2-08 — [API2][FR-07] Malformed JSON returns an HTML page with a stack trace
- Linked TC: TC-API2-DP-10 · Severity: Medium (information disclosure)
- Steps to reproduce: `POST /api/cart` with `Content-Type: application/json` and the raw body `{"id":1,`
- Expected: `400` with a JSON error body (`error`/`message`), no stack trace, no internal paths — Assumption A10, O5.
- Actual: `400` with an **HTML** page: `<pre>SyntaxError: Expected double-quoted property name in JSON at position 8 (line 1 column 9)<br> at JSON.parse (<anonymous>)<br> at parse (<local path>\…\node_modules\body-parser\…)` — the stack trace exposes the server's file-system path and libraries.
- Root cause (source inspection): `app.use(bodyParser.json())` with no error-handling middleware, so Express's default handler renders the error with its stack (no `NODE_ENV=production`).
- GitHub Issue: [kqanGit/eshop-sut#201](https://github.com/kqanGit/eshop-sut/issues/201)

## Failures closed as spec ambiguity (not bugs) — tester, CHECKPOINT 8
| TC | Assumption | Actual |
|---|---|---|
| SEC-01 garbage token | A7: invalid token → `401` | `403 {"error":"Forbidden"}` |
| SEC-03 payload tampered (`role:"admin"`) | A7 | `403 {"error":"Forbidden"}` |
| SEC-04 `alg:none` token | A7 | `403 {"error":"Forbidden"}` |

The token is rejected in all three; only the status differs (missing header → `401`). Same decision as API1/API3. (The group's #183 reports this as a bug.)

## Test fixed after execution — tester, CHECKPOINT 8
- SCH-02 (cart schema): in run 3 it ran on `test@eshop.com`, whose cart already held the invalid lines written by earlier DD rows, so the schema check failed for reasons unrelated to SCH-02. Verdict: test wrong → moved to `API2-Flow` on a freshly registered user. Re-run 08/12/2026: Pass (`reports/newman/API2-SCH-02-rerun.html`).

## Inconclusive pass
- SEC-08 (tampered cart price → order total): passed, but only because checkout takes `total_amount` from the client; it does not show that the cart price is safe (see BUG-API2-04).
