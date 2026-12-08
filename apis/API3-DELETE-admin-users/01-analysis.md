# API3 – `DELETE /api/admin/users/:id` (FR-19, Pool C) · Analysis

> Skill `api-test-design`, Steps 1–5. Mỗi bước: AI draft → CHECKPOINT → bạn duyệt → viết "Step-by-step explanation" → thêm audit row vào `ai/audit-report.md`.

## 0. Spec quotes
Source: https://github.com/ttbhanh/eshop-sut (`api_specification.md`, `README.md` v2.0 – 2026-05-14).

| ID | Source | Verbatim |
|---|---|---|
| Q1 | api_specification.md (header) | "**Base URL:** `http://localhost:3000`" |
| Q2 | api_specification.md §6 | "*Tất cả API dưới đây yêu cầu `Authorization: Bearer <token>` và tài khoản phải có quyền Admin.*" |
| Q3 | api_specification.md §6.1 | "**Xóa người dùng:** `DELETE /api/admin/users/:id`" (no body, no response given) |
| Q4 | api_specification.md §6.1 | "**Lấy danh sách người dùng:** `GET /api/admin/users`" |
| Q5 | api_specification.md §1.1 | register success: `{"message": "User registered successfully", "id": 1}` (the `id` used as `:id`) |
| Q6 | api_specification.md §1.2 | login returns "JWT `token` và thông tin `user`" |
| Q7 | README FR-19 | "Admin xem danh sách tất cả người dùng (không lộ mật khẩu)." |
| Q8 | README FR-19 | "Admin có thể xóa người dùng, **ngoại trừ không được xóa chính tài khoản đang đăng nhập**." |
| Q9 | README FR-12 | "Phân hệ Admin chỉ dành cho tài khoản có `role = 'admin'`." |
| Q10 | README FR-12 | "**Tất cả** các API Admin (`/api/admin/*`) … đều phải yêu cầu: 1. Token JWT hợp lệ. 2. `role = 'admin'` trong Token." |
| Q11 | README SEC-02 | "Các API có tính bảo mật phải yêu cầu JWT Token hợp lệ." |
| Q12 | README SEC-03 | "API Admin phải kiểm tra `role = 'admin'` trong Token, không chỉ kiểm tra sự tồn tại của Token." |
| Q13 | README SEC-05 | "Truy vấn CSDL phải dùng Parameterized Query, không nối chuỗi trực tiếp." |
| Q14 | README §1 | Default accounts: an Admin and a "User test" (`test@eshop.com`) |

Out of scope: the admin UI page (FR-19 list rendering, confirmation dialog if any).

## Spec ambiguities & assumptions
*(AI draft; Q-A…Q-F accepted as proposed by the tester at CHECKPOINT 1, 08/12/2026: "Đồng ý theo gợi ý")*

| # | Spec nói / không nói gì | Draft assumption | Lý do / nguồn |
|---|---|---|---|
| A1 | No success status / body for the delete | `200` (or `204`); if a body is returned it is JSON. The real effect is checked through `GET /api/admin/users` (user no longer listed) | RFC 9110 §9.3.5, §15.3; Q4 is the only way to observe users |
| A2 | `:id` of a user that does not exist (never existed / already deleted) | `404` | RFC 9110 §15.5.5; spec silent |
| A3 | `:id` not a positive integer (`abc`, `0`, `-1`, `1.5`, very large) | `400` (or `404`), never `5xx`, nobody deleted | A10-style rule from API1/API2; spec silent |
| A4 | Admin deletes **their own** account (Q8) | Rejected — `400` or `403`; the admin still exists and can still log in | Q8 (spec fact: not allowed; status is an assumption) |
| A5 | Admin deletes **another admin** | allowed (Q8 forbids only "chính tài khoản đang đăng nhập") | Q8 read literally |
| A6 | Missing / invalid / tampered token | `401`, nobody deleted | Q2, Q10, Q11 (SEC-02); RFC 9110 §15.5.2 |
| A7 | Valid token of a normal user | `403`, nobody deleted | Q9, Q10, Q12 (SEC-03); RFC 9110 §15.5.4 |
| A8 | After deletion, can the deleted user log in? | No — login with the old credentials fails (`400`/`401`) | "xóa người dùng" = the account no longer exists |
| A9 | Token issued **before** deletion (stale token) | Rejected on protected APIs (`401`/`403`) | Q11 "JWT Token hợp lệ" — token of a non-existing user is not valid (same as API2 A16) |
| A10 | What happens to the deleted user's orders / cart | recorded only (spec silent — cascade delete, keep, or refuse are all possible) | Spec silent |
| A11 | Deleting the same id twice | 2nd call → `404` (A2); idempotent effect: still not listed, no `5xx` | RFC 9110 §9.2.2 (DELETE is idempotent in effect) |
| A12 | Request carries a body / query string | Ignored (DELETE has no defined body semantics) | RFC 9110 §9.3.5 |
| A13 | Can an email be re-registered after its user is deleted? | recorded only | Spec silent; FR-01 "Email … duy nhất" applies to existing users |
| A15 | `:id` with a leading zero (`07`) | Record only: deleting user 7 or `400`/`404` both accepted; Fail on `5xx` or a different user deleted | Tester decision Q-G (a), CHECKPOINT 3 |
| A16 | Deleting X changes nobody else's data (orders of other users) | Other users' orders unchanged — asserted (EXT-02) | FR-19 deletes **one** user · added in Step 8 (G2) |
| A17 | A newly registered user starts with an empty cart | Asserted, even if the user id is reused (EXT-04) | FR-07 cart is per user (API2 A12) · Step 8 (G4) |
| A18 | `forgot-password` with a deleted user's email | `400`/`404`, no `resetToken`; in any case the account must not become usable again (EXT-05) | FR-03 "Email đã đăng ký" — a deleted email is no longer registered · Step 8 (G7) |
| A14 | Response must not leak a password / hash or stack trace | Asserted on every response | Q7 (FR-19 "không lộ mật khẩu"), SEC-01 |

## 1. Inputs, state, outputs
| # | Variable | Kind | Type | Spec quote |
|---|---|---|---|---|
| V1 | `:id` | path | integer user id (Q5) | Q3, Q5 |
| V2 | `Authorization` | header | `Bearer <JWT>` | Q2, Q10, Q11 |
| V3 | Body / query string | body / query | none expected | Q3 (A12) |
| S1 | Caller | state | anonymous / normal user / admin / invalid token / deleted user's token | Q2, Q9, Q10 |
| S2 | Target user | state | exists (normal user) / exists (admin) / is the caller / never existed / already deleted | Q3, Q8, A2, A5 |
| S3 | Target's data | state | none / has a cart / has orders | A10 |
| S4 | Target's sessions | state | target has a token issued before deletion | A9 |
| O1 | Status code | output | integer | A1–A7 (assumptions) |
| O2 | Response body | output | JSON (message), no password / stack trace | A1, A14 |
| O3 | `GET /api/admin/users` after the call | output (side effect) | target absent / still present | Q4 |
| O4 | `POST /api/login` of the target | output (side effect) | fails after deletion | Q6, A8 |
| O5 | Target's old token on a protected API (e.g. `GET /api/users/me`) | output (side effect) | rejected | A9 |
| O6 | Caller still exists (self-delete case) | output (side effect) | admin still listed / can log in | Q8, A4 |
| O7 | Target's orders in `GET /api/admin/orders` | output (side effect) | recorded only | A10 |

## 2. Equivalence partitions
*(AI draft; approved by the tester at CHECKPOINT 2, 08/12/2026: "Duyệt, sang Bước 3"; M2 kept as Blocked)*. Equivalence views (Kaner & Bach): **S** specified · **P** equivalent paths · **I** intuitive · **R** risk-based. Garbage / tampered / `alg:none` tokens and SQL injection in `:id` are left to Step 5; "already deleted", stale token and target-with-orders to Step 4.

| Partition # | Variable | Description / boundaries | Valid? | Equivalence view | Spec source |
|---|---|---|---|---|---|
| P1 | V1 `:id` | Id of an existing **normal user** (not the caller) | Valid → `200`/`204`, user gone | S | Q3, Q8, A1 |
| P2 | V1 | Id of **another admin** | Valid → deleted | S, P | Q8, A5 |
| P3 | V1 | Id of the **caller (self)** | Invalid → `400`/`403`, admin still exists | S | Q8, A4 |
| P4 | V1 | Positive integer, **no such user** (never existed) | Invalid → `404` | I | A2 |
| P5 | V1 | `0` | Invalid → `400`/`404` | I, R | A3 |
| P6 | V1 | Negative integer (`-1`) | Invalid → `400`/`404` | I | A3 |
| P7 | V1 | Decimal (`1.5`, using an existing id: `<n>.5`) | Invalid → `400`/`404`, user `<n>` **not** deleted | R (parseInt truncation) | A3 |
| P8 | V1 | Non-numeric (`abc`) | Invalid → `400`/`404` | S ("id") | A3 |
| P9 | V1 | Numeric prefix + letters (`<n>abc`) | Invalid → `400`/`404`, user `<n>` **not** deleted | R (lenient parsing) | A3 |
| P10 | V1 | Empty segment (`/api/admin/users/`) | Invalid → `404`/`405`, nobody deleted | I | A3 |
| P11 | V2 `Authorization` | Valid admin token | Valid | S | Q2, Q10 |
| P12 | V2 | Header missing | Invalid → `401` | S | Q2, Q11, A6 |
| P13 | V2 | Valid token of a **normal user** | Invalid → `403` | S | Q9, Q10, Q12, A7 |
| P14 | V3 body/query | None | Valid | S | Q3 |
| P15 | V3 | JSON body naming **another** id (`{"id": <m>}`) | Valid, body ignored → only path id deleted, `<m>` still listed | R | A12 |
| P16 | V3 | Query string naming another id (`?id=<m>`) | Valid, ignored → only path id deleted | R | A12 |

### Minimum set
Valid cases combine valid classes; each invalid case covers exactly one invalid class (others valid: admin token, no body). Every case that expects a rejection also checks that **nobody** was deleted (`GET /api/admin/users` count unchanged).

| TC | Partitions tested | Inputs | Expected |
|---|---|---|---|
| M1 | P1, P11, P14 | admin · `DELETE /api/admin/users/<new user>` | `200`/`204`; user not in `GET /api/admin/users` |
| M2 | P2, P11, P14 | admin · id of a 2nd admin | Deleted (A5) — needs a 2nd admin account (Step 4 precondition) |
| M3 | P3 | admin · own id | `400`/`403`; admin still listed, can log in |
| M4 | P4 | admin · `999999` | `404` |
| M5 | P5 | admin · `0` | `400`/`404` |
| M6 | P6 | admin · `-1` | `400`/`404` |
| M7 | P7 | admin · `<n>.5` | `400`/`404`; user `<n>` still listed |
| M8 | P8 | admin · `abc` | `400`/`404` |
| M9 | P9 | admin · `<n>abc` | `400`/`404`; user `<n>` still listed |
| M10 | P10 | admin · `/api/admin/users/` | `404`/`405`; nobody deleted |
| M11 | P12 | no token · id of a new user | `401`; user still listed |
| M12 | P13 | normal-user token · id of another new user | `403`; user still listed |
| M13 | P15 | admin · path `<n>`, body `{"id": <m>}` | `<n>` deleted, `<m>` still listed |
| M14 | P16 | admin · path `<n>?id=<m>` | `<n>` deleted, `<m>` still listed |

Note (M2): the spec offers no API to create or promote an admin (`POST /api/register` has no role, the seed has one admin). Proposal: keep M2 in the set but mark it **Blocked** (not executable black-box).

## 3. Boundary values
*(AI draft; approved at CHECKPOINT 3, 08/12/2026; Q-G answered (a) by the tester)*. The spec states **no** range for `:id`; the only ordered edges that exist black-box are (a) the lowest possible id (`1`, ids are positive integers per Q5) and (b) the **highest existing id** `N`, read from `GET /api/admin/users` right before the test. Numeric extremes are tested as extremes only (no invented maximum). Representation variants of a valid id are a non-ordered domain → best representatives. `Authorization` and body have no ordered domain; token-expiry boundary is N/A (not reachable black-box without waiting for / forging an expiry).

| # | Partition tested | Values (b−u / b / b+u / extremes) | Expected |
|---|---|---|---|
| b1 | Lower edge of `:id` (P4/P5) | `0` (= P5) / `1` / — | `0` → `400`/`404`, nobody deleted. `1` → **depends on who id 1 is** (looked up first): the caller → rejected (A4, P3); another user → deleted (P1); nobody → `404` |
| b2 | Upper edge of existing ids (P1/P4) | `N` (newest user, registered by the test) / `N+1` | `N` → deleted (`200`/`204`), gone from the list · `N+1` → `404`, user count unchanged |
| b3 | Numeric extremes (P4) | `2147483647` · `2147483648` · `9007199254740993` · 1 000-digit number | `404` (or `400`), never `5xx`, nobody deleted |
| b4 | Representations of a valid id `<n>` (P7/P9) | `<n>.0` · `+<n>` · `<n>e0` · `0x<hex n>` · `%20<n>` · `<n>%20` | Not a plain positive integer → `400`/`404`, user `<n>` **still listed** (A3) |
| b5 | Leading zero `0<n>` (P1/P9) | `0<n>` (e.g. `07` for user 7) | **Q-G = (a), record only:** deleting user `<n>` or `400`/`404` are both accepted; **Fail** only on `5xx` or if a **different** user is deleted |

Notes
- Every rejected boundary also asserts "user count unchanged" (same oracle as Step 2).
- b1 with id `1`: the seed admin may well be id 1 — then b1 is a second, boundary-driven check of the self-delete rule (Q8). The expected result is decided at run time from the list, never from the source code.
- b2 uses a freshly registered user so that `N` is known and its deletion harms no other test.

## 4. State model
*(AI draft; approved at CHECKPOINT 4, 08/12/2026: "Duyệt, sang Bước 5")*. The endpoint **changes state** (user: exists → deleted). Resource = the target user account; the actor of each event is in brackets. States: **U0** no user with this id · **U1** user exists (normal user; may own a cart / orders) · **U2** user deleted · **A** the calling admin itself.

| # | Current state | Event (API call + actor) | Next state | Allowed? | Spec source |
|---|---|---|---|---|---|
| T1 | U1 | `DELETE /api/admin/users/:id` [admin] | U2 — not in `GET /api/admin/users`, user count −1, other users untouched | Yes | Q3, Q4 |
| T2 | U2 | `DELETE` same id again [admin] | U2 — `404`, count unchanged | Repeat event (idempotency) | A2, A11 |
| T3 | U0 | `DELETE` [admin] | U0 — `404` | No (nothing to delete) | A2 |
| T4 | U1 | `DELETE` [normal user] | U1 — `403` | No | Q10, Q12, A7 |
| T5 | U1 | `DELETE` [anonymous] | U1 — `401` | No | Q11, A6 |
| T6 | A | `DELETE` own id [admin] | A — `400`/`403`, admin still listed, can still log in and call admin APIs | No | Q8, A4 |
| T7 | U2 | `POST /api/login` with the old credentials [deleted user] | U2 — login fails | No | A8 |
| T8 | U2 | Token issued **before** deletion on `GET /api/users/me` [deleted user] | U2 — `401`/`403` | No (stale credentials) | Q11, A9 |
| T9 | U1 with cart + order | `DELETE` [admin] | U2 — deleted, never `5xx`; what happens to the order in `GET /api/admin/orders` **recorded only** | Yes | A10 (Q-E) |
| T10 | U2 | `POST /api/register` with the same email [anonymous] | recorded only (new account U1′ or rejected) | ? | A13 (Q-F) |
| T11 | U2 → U1′ | Delete newest user `N`, register a new user (may receive id `N` again), then use the **old** token of `N` on `GET /api/users/me` | Old token rejected (`401`/`403`) and **never** returns the new user's profile | No | Q11, A9 |

Setup transition (not tested on its own): U0 → U1 by `POST /api/register` + `POST /api/login` (Q5, Q6).

### Test cases (0-switch coverage + repeat + stale credentials)
| ST | Covers | Sequence (each case registers its own fresh users) | Expected |
|---|---|---|---|
| ST-01 | T1 | list → delete user X → list | `200`/`204`; X absent; count −1; another fresh user Y still listed |
| ST-02 | T1 → T2 | delete X → delete X again | 2nd: `404`, never `5xx`, count unchanged |
| ST-03 | T1 → T7 | delete X → login as X | Login fails (`400`/`401`), no token |
| ST-04 | T1 → T8 | X logs in (token) → admin deletes X → `GET /api/users/me` with X's token | `401`/`403` |
| ST-05 | T6 | admin deletes own id → list → admin logs in → admin `GET /api/admin/users` | `400`/`403`; admin still listed; login and admin call succeed |
| ST-06 | T9 | X adds product 4 to cart, checks out → admin deletes X → `GET /api/admin/orders` | Delete `200`/`204`, never `5xx`; order list response recorded |
| ST-07 | T1 → T10 | delete X → register again with X's email | Recorded only (status + whether login works) |
| ST-08 | T11 | X = newest user (id N), X logs in → admin deletes X → register Z → `GET /api/users/me` with X's old token | Old token `401`/`403`; response never contains Z's email |

T3, T4, T5 are already covered by the Step 2 minimum set (M4, M12, M11) — not repeated here.

## 5. Security & schema checklist
*(AI draft — waiting for CHECKPOINT 5)*. Every security case targets a **fresh disposable user X** and asserts, besides the status, that X is **still listed** and the user count is unchanged (`GET /api/admin/users` with the real admin token before/after).

| Check | Applicable? | Trace | Note / case |
|---|---|---|---|
| No `Authorization` header | Yes | SEC-02 | M11 (Step 2) |
| Garbage token (`Bearer not.a.jwt`) | Yes | SEC-02 | SEC-01 |
| Token without `Bearer ` prefix (admin token) | Yes | SEC-02 | SEC-02 |
| User token, payload changed to `role:"admin"`, signature kept | Yes | SEC-02, SEC-03 | SEC-03 — the main privilege-escalation attempt on an admin API |
| `alg: none` token claiming `role:"admin"` | Yes | SEC-02, SEC-03 | SEC-04 |
| Token with `role:"admin"` **signed with another key** (HMAC with a random secret, made in the pre-request script — no server key needed) | Yes | SEC-02, SEC-03 | SEC-05 |
| Expired token | N/A | SEC-02 | Needs the server key or waiting for expiry; not executable black-box |
| Normal user calling the admin endpoint | Yes | SEC-03, FR-12 | M12 (Step 2) |
| Normal user deleting **their own** account through the admin endpoint | Yes | SEC-03, FR-12 | SEC-06 — `403`, user still exists (owning your id does not grant admin rights) |
| Path-variant bypass of the admin check with a **user** token (`/api/Admin/users/<n>`, `/api/admin/users/<n>/`, `/api//admin/users/<n>`) | Yes | SEC-03, FR-12 | SEC-07 — never deletes; `403`/`404` |
| Stale token of a deleted user | Yes | SEC-02, A9 | ST-04, ST-08 (Step 4) |
| SQL injection in `:id` | Yes | SEC-05 | SEC-08…SEC-10 — the dangerous outcome is **mass deletion**, so the oracle is the user count + admin still listed |
| Mass assignment (`role`, `id` in body) | N/A | SEC-06 | No body; a body is ignored (P15) |
| Business-logic rule: no self-delete | Yes | FR-19 (Q8) | M3 / ST-05 — traced to FR-19, not to a SEC id |
| Sensitive data exposure in the response (`password`, hash, token, stack trace, SQLite text) | Yes | FR-19 (Q7), SEC-01 (exposure) | SCH-01…SCH-04 |
| Password field in `GET /api/admin/users` (oracle API) | Yes | FR-19 (Q7) | SCH-05 |
| Stored payload / UI escaping | N/A | SEC-04 (UI) | No user-supplied text is stored by this endpoint |
| Plain-text password storage, OTP | N/A | SEC-01, SEC-07 | Not reachable from this endpoint |

### Security cases
| TC | Request | Expected |
|---|---|---|
| SEC-01 | `Authorization: Bearer not.a.jwt` · `DELETE /api/admin/users/<X>` | `401` (A6); X still listed |
| SEC-02 | `Authorization: <admin token>` (no `Bearer `) | `401`; X still listed |
| SEC-03 | user token with payload `role:"admin"`, original signature | `401` (or `403`); X still listed |
| SEC-04 | `alg:"none"` token, payload of the user with `role:"admin"`, empty signature | `401` (or `403`); X still listed |
| SEC-05 | token `{id: <user>, role:"admin"}` signed HS256 with a random secret | `401` (or `403`); X still listed |
| SEC-06 | user token · `DELETE /api/admin/users/<own id>` | `403`; the user still listed and can still log in |
| SEC-07 | user token · `DELETE /api/Admin/users/<X>`, `/api/admin/users/<X>/`, `/api//admin/users/<X>` | each: `403`/`404`, never `2xx`; X still listed |
| SEC-08 | admin · `DELETE /api/admin/users/<X>%20OR%201%3D1` (`<X> OR 1=1`) | `400`/`404`; **user count unchanged**, admin still listed; no DB error |
| SEC-09 | admin · `DELETE /api/admin/users/%27` (lone `'`) and `/<X>%27` | `400`/`404`, never `5xx`, no SQLite text; X still listed |
| SEC-10 | admin · `DELETE /api/admin/users/0%20OR%20id%3D<X>` and `/<X>%3B%20DROP%20TABLE%20users` | `400`/`404`; X still listed, count unchanged, admin can still log in |

### Schema checks
| TC | Response | Checked |
|---|---|---|
| SCH-01 | Success (M1) | `200` → `Content-Type: application/json`, object, optional `message` string; `204` → empty body. No `password`, `token`, `stack` |
| SCH-02 | `404` (M4) | JSON object with `error` or `message` string; not HTML; no stack / SQLite text |
| SCH-03 | `401` (M11) | Same error schema |
| SCH-04 | `403` (M12) and `400` (M8) | Same error schema |
| SCH-05 | `GET /api/admin/users` (oracle) | Array of objects with `id` integer and `email` string; **no** `password` key on any element (Q7) |

### Response JSON Schema
```json
{
  "success": {
    "type": "object",
    "properties": { "message": { "type": "string" } },
    "not": { "anyOf": [ { "required": ["password"] }, { "required": ["token"] }, { "required": ["stack"] } ] }
  },
  "error": {
    "type": "object",
    "anyOf": [
      { "required": ["error"], "properties": { "error": { "type": "string" } } },
      { "required": ["message"], "properties": { "message": { "type": "string" } } }
    ],
    "not": { "required": ["stack"] }
  },
  "usersList": {
    "type": "array",
    "items": {
      "type": "object",
      "required": ["id", "email"],
      "properties": { "id": { "type": "integer" }, "email": { "type": "string" } },
      "not": { "required": ["password"] }
    }
  }
}
```

## Step-by-step explanation
<!-- 1 đoạn / bước: làm gì (thuật ngữ slide) · vì sao (slide/spec) · AI đề xuất gì, bạn sửa gì ở checkpoint -->
