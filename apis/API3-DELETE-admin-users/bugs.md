# API3 – `DELETE /api/admin/users/:id` · Bugs

| Bug | Title | Severity | Linked TC | GitHub Issue |
|---|---|---|---|---|
| BUG-API3-01 | A normal user can delete any user account (role not checked) | Critical | DP-12, SEC-06, SEC-07 | [kqanGit/eshop-sut#191](https://github.com/kqanGit/eshop-sut/issues/191) |
| BUG-API3-02 | An admin can delete their own account and is locked out | High | DP-03 | [kqanGit/eshop-sut#192](https://github.com/kqanGit/eshop-sut/issues/192) |
| BUG-API3-03 | `200 "User deleted"` returned for a user id that does not exist | Medium | DP-04, BVA-03, ST-02, BVA-01, BVA-04…07 | [kqanGit/eshop-sut#193](https://github.com/kqanGit/eshop-sut/issues/193) |
| BUG-API3-04 | Malformed `:id` is not rejected (`200 "User deleted"`, nothing deleted) | Low | DP-05…09, BVA-11, EXT-03, SEC-08, SEC-09a/b, SEC-10a/b | [kqanGit/eshop-sut#194](https://github.com/kqanGit/eshop-sut/issues/194) |
| BUG-API3-05 | Non-canonical forms of an id (`5.0`, `+5`, `5e0`, ` 5`, `5 `) delete user 5 | Low | BVA-08, BVA-09, BVA-10, BVA-12, BVA-13 | [kqanGit/eshop-sut#195](https://github.com/kqanGit/eshop-sut/issues/195) |
| BUG-API3-06 | The token of a deleted user is still accepted | High | ST-04, ST-08, EXT-01 | [kqanGit/eshop-sut#188](https://github.com/kqanGit/eshop-sut/issues/188) (existing issue by Quang — duplicate, not re-filed) |

Common environment: Windows 11, Node v24.9.0, Newman 6.2.3, backend `http://localhost:3000` freshly started (seed: admin id 1, test user id 2), 08/12/2026, header `X-Student-Id: 23120337` on every request. `<X>` = id of a user registered with `POST /api/register` just before the test. Tokens are redacted (`<admin token>`, `<user token>`). Evidence: `reports/newman/API3-DD.html`, `reports/newman/API3-Flow.html` (+ `.json`), `screenshots/API3/`. Verdicts decided by the tester at CHECKPOINT 8 (08/12/2026). Root causes come from **source inspection** (`backend/server.js`), read only after the failures were confirmed.

## BUG-API3-01 — [API3][FR-12] A normal user can delete any user account (role not checked)
- Linked TC: TC-API3-DP-12, SEC-06, SEC-07 · Severity: Critical · Trace: SEC-03, FR-12
- Preconditions: fresh backend start; `test@eshop.com` logged in (normal user, `role = 'user'`); fresh user X registered.
- Steps to reproduce:
  1. `DELETE /api/admin/users/<X>` · `Authorization: Bearer <user token>`
  2. `GET /api/admin/users` (admin token) → X is gone.
  3. Same with the user's own id (`DELETE /api/admin/users/<own id>` with that user's token), and with `/api/Admin/users/<X>` or `/api/admin/users/<X>/`.
- Expected: `403`, nobody deleted — README FR-12 "**Tất cả** các API Admin (`/api/admin/*`) … đều phải yêu cầu: … `role = 'admin'` trong Token"; SEC-03 "API Admin phải kiểm tra `role = 'admin'` trong Token, không chỉ kiểm tra sự tồn tại của Token."
- Actual: `200 {"message":"User deleted"}`; the target is removed from `GET /api/admin/users` in every variant (only `/api//admin/users/<X>` gives `404`).
- Root cause (source inspection): the route is `app.delete("/api/admin/users/:id", authenticateToken, …)` — only `authenticateToken` (signature check); there is no role check.
- Note: tokens whose payload was changed to `role:"admin"` (tampered, `alg:none`, other key) are correctly rejected (SEC-03…05 pass) — the hole is that a *genuine* user token is enough.
- GitHub Issue: [kqanGit/eshop-sut#191](https://github.com/kqanGit/eshop-sut/issues/191)

## BUG-API3-02 — [API3][FR-19] An admin can delete their own account and is locked out
- Linked TC: TC-API3-DP-03 · Severity: High
- Preconditions: fresh backend start; admin logged in (id 1).
- Steps to reproduce:
  1. `DELETE /api/admin/users/1` · `Authorization: Bearer <admin token>`
  2. `GET /api/admin/users` (admin token) → admin id 1 is no longer listed.
  3. `POST /api/login {"email": "admin@eshop.com", "password": "<admin password>"}`
- Expected: rejected (`400`/`403`, Assumption A4), admin still listed and able to log in — README FR-19 "Admin có thể xóa người dùng, **ngoại trừ không được xóa chính tài khoản đang đăng nhập**."
- Actual: `200 {"message":"User deleted"}`; the admin disappears from the list and login returns `401` — the system has no admin left until the database is re-seeded.
- Root cause (source inspection): the handler runs `DELETE FROM users WHERE id = ?` without comparing `req.params.id` with `req.user.id`.
- GitHub Issue: [kqanGit/eshop-sut#192](https://github.com/kqanGit/eshop-sut/issues/192)

## BUG-API3-03 — [API3][FR-19] `200 "User deleted"` returned for a user id that does not exist
- Linked TC: TC-API3-DP-04, BVA-03, ST-02, BVA-01, BVA-04, BVA-05, BVA-06, BVA-07 · Severity: Medium
- Steps to reproduce (admin token): `DELETE /api/admin/users/999999` · `DELETE /api/admin/users/<max id + 1>` · `DELETE /api/admin/users/<X>` twice · `DELETE /api/admin/users/2147483647`, `…/2147483648`, `…/9007199254740993`, `…/<"9" × 1000>`
- Expected: `404` (Assumption A2, A11; RFC 9110 §15.5.5) — the second delete must not report a deletion again.
- Actual: `200 {"message":"User deleted"}` every time; the user count does not change (nothing was deleted).
- Root cause (source inspection): the callback ignores `err` and `this.changes` and always answers `{"message":"User deleted"}`.
- GitHub Issue: [kqanGit/eshop-sut#193](https://github.com/kqanGit/eshop-sut/issues/193)

## BUG-API3-04 — [API3][FR-19] Malformed `:id` is not rejected
- Linked TC: TC-API3-DP-05, DP-06, DP-07, DP-08, DP-09, BVA-11, EXT-03, SEC-08, SEC-09a, SEC-09b, SEC-10a, SEC-10b · Severity: Low
- Steps to reproduce (admin token): `DELETE /api/admin/users/` + `0` · `-1` · `<X>.5` · `abc` · `<X>abc` · `0x<X in hex>` · `%23` · `%3F` · `<X>%2F..` · `*` · `<X>%20OR%201%3D1` · `%27` · `<X>%27` · `0%20OR%20id%3D<X>` · `<X>%3B%20DROP%20TABLE%20users`
- Expected: `400` (or `404`), never a success message (Assumption A3).
- Actual: `200 {"message":"User deleted"}`; nobody is deleted, no DB error. The SQL-injection strings are **not** executed (the query is parameterized — SEC-05 holds); the defect is the missing validation and the misleading success response.
- Root cause (source inspection): `req.params.id` is passed to the query without validation; see BUG-API3-03 for the constant response.
- GitHub Issue: [kqanGit/eshop-sut#194](https://github.com/kqanGit/eshop-sut/issues/194)

## BUG-API3-05 — [API3][FR-19] Non-canonical forms of an id delete that user
- Linked TC: TC-API3-BVA-08, BVA-09, BVA-10, BVA-12, BVA-13 · Severity: Low
- Steps to reproduce (admin token, fresh user X): `DELETE /api/admin/users/<X>.0` · `/%2B<X>` · `/<X>e0` · `/%20<X>` · `/<X>%20`
- Expected: `400`/`404` and X still listed (Assumption A3: `:id` must be a plain positive integer; tester verdict: bug).
- Actual: `200`; X is deleted.
- Root cause (source inspection): the raw string is bound to `id = ?`; SQLite's numeric affinity converts `'5.0'`, `'+5'`, `'5e0'`, `' 5'` to 5.
- GitHub Issue: [kqanGit/eshop-sut#195](https://github.com/kqanGit/eshop-sut/issues/195)

## BUG-API3-06 — [API3][SEC-02] The token of a deleted user is still accepted
- Linked TC: TC-API3-ST-04, ST-08, EXT-01 · Severity: High
- Preconditions: fresh backend start; fresh user X registered and logged in (token kept).
- Steps to reproduce:
  1. `DELETE /api/admin/users/<X>` (admin token) → `200`
  2. `GET /api/users/me` · `Authorization: Bearer <X's old token>`
  3. `PUT /api/users/me {"name": "Ghost", "shipping_address": "QA", "phone": "0912345678"}` with the same token
- Expected: `401`/`403` (Assumption A9) — SEC-02 "Các API có tính bảo mật phải yêu cầu JWT Token hợp lệ"; a token of an account that no longer exists is not valid.
- Actual: both calls `200`. (The deleted account is not re-created, and the old token does not see a newly registered user — ids are not reused.)
- Root cause (source inspection): `authenticateToken` only verifies the JWT signature; it never checks that `req.user.id` still exists.
- Same root cause as API2 TC-API2-ST-06 (stale token on `POST /api/cart`) — report once, linking both test cases.
- GitHub Issue: [kqanGit/eshop-sut#188](https://github.com/kqanGit/eshop-sut/issues/188) (existing issue by Quang — duplicate, not re-filed)

## Failures closed as spec ambiguity (not bugs) — tester, CHECKPOINT 8
| TC | Assumption | Actual |
|---|---|---|
| SEC-01 garbage token | A6: invalid token → `401` | `403 {"error":"Forbidden"}` (missing header → `401`, as expected) |

## Recorded only (no verdict by design)
- ST-06: the order of a deleted user stays in `GET /api/admin/orders` with `user_name: null` (orphan order) — A10, Q-E.
- ST-07: the email of a deleted user can be registered again (`200`) and the new account logs in — A13, Q-F.
- BVA-14: `0<X>` deletes X (allowed by A15, Q-G (a)).

## Test fixed during execution (not product bugs)
- Run 1: the self-delete (DP-03) was accepted mid-run, so the following Flow cases ran with a deleted admin's token → DP-03 / BVA-01 moved to the end of `API3-Flow`.
- Run 2: Newman cast `0`, `9007199254740993` and the 1 000-digit id to numbers (the request went to `/api/admin/users/` or a rounded id) → data file values prefixed with `p:`. Run 3 is the reported run.
