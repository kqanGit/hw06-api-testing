# API3 – `DELETE /api/admin/users/:id` · Human extension (≥ 5 cases AI missed)

| TC | What it tests | Why the AI missed it — tester | AI draft analysis (reference) |
|---|---|---|---|
| EXT-01 (G1) | Stale token of a deleted user on `PUT /api/users/me` → `401`/`403`, account not re-created | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Model limitation** — one representative per transition (ST-04 read path only); read vs write use of a stale token was not split |
| EXT-02 (G2) | Deleting X (with an order) leaves Y's orders identical in `my-orders` and `admin/orders` | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Characteristic of the API** — the spec is silent on cascade, so the AI made the whole side effect record-only instead of asserting the defined part (others' data) |
| EXT-03 (G3) | `%23`, `%3F`, `{X}%2F..`, `*` in `:id` → `400`/`404`, nobody deleted | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Prompt quality** — special characters were explored only as SQL characters (`'`, `;`, space) |
| EXT-04 (G4) | User registered after a deletion (possibly with the reused id) gets an empty cart | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Missing SUT context + model limitation** — the cart is another API and lives in RAM; the AI reasoned only about this endpoint's state |
| EXT-05 (G7) | Deleted email → `forgot-password` / `reset-password` cannot bring the account back | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Model limitation** — login (ST-03) was the only way back in that was considered; the password-reset flow is in another FR |

*Column "Why the AI missed it — tester" written by the tester (08/12/2026, same sentence as API1/API2). The last column is the AI's draft analysis, kept for reference. Category in the HW06 terms: characteristic of the API / spec (the spec does not mention or clearly describe the case).*

New assumptions (added to `01-analysis.md`): **A16** others' orders unchanged · **A17** new user starts with an empty cart · **A18** deleted email gets no reset token.

## Gap list (AI, Step 8 — produced on the tester's request "Liệt kê gap list")
Classes / states / threats not covered by the 46 audited executable cases. Sources: Steps 1–5, the SRS, and — for this audit step only — the "What to cover" list of `HW06_Group_Task_Assignment.md` (not used during generation). The tester chooses which gaps become `EXT` cases.

| # | Gap | Source it comes from | Why the generated set missed it (draft) |
|---|---|---|---|
| G1 | Stale token of a deleted user on a **write** API (`POST /api/cart`, `PUT /api/users/me`) — ST-04 only tried the read API `/me` | "What to cover" (state transitions) · A9 | Model limitation: one representative per transition, read vs write paths not split. Note: API2 ST-06 already tests the cart path from the cart side |
| G2 | After deleting a user with an order, **other users' orders** are untouched and the order totals in `GET /api/admin/orders` are unchanged — ST-06 only records | "What to cover" ("kiểm tra đơn hàng còn đúng không") · A10 | Spec silent on cascade → the AI made the whole side effect record-only instead of asserting the part that is defined (others' data must not change) |
| G3 | **Special characters** in `:id`: `%23` (`#`), `%3F` (`?`), `%2F` (`/`, e.g. `{X}%2F..`), `*` | "What to cover" ("ký tự đặc biệt") · A3 | Prompt quality: special characters were only explored as SQL characters (`'`, `;`, space) |
| G4 | **Id reuse + in-memory cart**: X adds to the cart, X is deleted, Z registers and receives id N again → Z's `GET /api/cart` must be empty | Cross-API (FR-07 × FR-19), A9 | Model limitation: reasoned about this endpoint's state only; the cart lives in another API and in RAM (missing SUT context) |
| G5 | **Valid** representation of X: percent-encoded digits (`%3{d}…` decodes to X) → must delete X like the plain id | RFC 3986 §2.1 (percent-decoding) · b4 | Model bias towards invalid variants: every representation in b4 was assumed to be rejected |
| G6 | Lower-case scheme `Authorization: bearer <admin>` → must be **accepted** | RFC 9110 §11.1 (auth scheme is case-insensitive) · SEC-02 | Security checklist only produced invalid token variants, never a valid variant of the header |
| G7 | `POST /api/forgot-password` / `reset-password` with a **deleted** user's email must not issue a usable reset or re-activate the account | FR-03 (password reset) × FR-19 · SEC-07 | Model limitation: only login (ST-03) was considered as a way back in |
| G8 | **Collateral damage**: another user Y's token keeps working (`GET /api/users/me` 200) after X is deleted | FR-19 (delete one user) | "count −1" was taken as enough; sessions of other users were never checked |
| G9 | `X-HTTP-Method-Override: DELETE` on `POST /api/admin/users/{X}` with a **user** token → nobody deleted | OWASP API Security Top 10 – API5:2023 (function-level authorization) | Prompt quality: the security prompt listed token / SQLi / path threats, not HTTP-method tricks |
| G10 | Deleting a user who is **currently locked out** (FR-02, 3 wrong logins) → delete works, no `5xx` | FR-02 × FR-19 (user state) | Model limitation: the target's state space was reduced to exists / deleted (+ cart/orders) |

Note for the report: writing at least one EXT case from your own idea (not from this list) makes the "AI missed" argument stronger.
