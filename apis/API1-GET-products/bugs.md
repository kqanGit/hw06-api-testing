# API1 – `GET /api/products` · Bugs

| Bug | Title | Severity | Linked TC | GitHub Issue |
|---|---|---|---|---|
| BUG-API1-01 | SQL injection through `search` exposes user emails and plain-text passwords | Critical | SEC-01, SEC-02, SEC-04, SEC-05 | [kqanGit/eshop-sut#178](https://github.com/kqanGit/eshop-sut/issues/178) |
| BUG-API1-02 | `500` + SQLite error leaked when `search` contains a single quote or a null byte | High | DP-13, EXT-05 | [kqanGit/eshop-sut#179](https://github.com/kqanGit/eshop-sut/issues/179) |
| BUG-API1-03 | `%` and `_` in `search` act as wildcards and return every product | Low | DP-11, DP-12 | [kqanGit/eshop-sut#180](https://github.com/kqanGit/eshop-sut/issues/180) |

Common environment: Windows 11, Node v24.9.0, Newman 6.2.3, backend `http://localhost:3000` freshly started (seed: 5 products, 3 categories), 07/12/2026, header `X-Student-Id: 23120337` on every request. Evidence: `reports/newman/API1-DD.html`, `reports/newman/API1-Flow.html` (+ `.json`). Verdicts decided by the tester at CHECKPOINT 8 (07/12/2026).

## BUG-API1-01 — [API1][FR-05] SQL injection through `search` exposes user emails and plain-text passwords
- Linked TC: TC-API1-SEC-01, SEC-02, SEC-04, SEC-05 · Severity: Critical
- Preconditions: fresh backend start; no authentication (public endpoint).
- Steps to reproduce:
  1. `GET /api/products?search=%27%20OR%20%271%27%3D%271` (`' OR '1'='1`)
  2. `GET /api/products?search=%25%27%20OR%201%3D1--` (`%' OR 1=1--`)
  3. `GET /api/products?search=%27%20UNION%20SELECT%20id%2C%20email%2C%20password%2C%20role%2C%201%2C%201%20FROM%20users--`
  4. `GET /api/products?search=%27%3B%20DROP%20TABLE%20products%3B--`
- Expected: `search` is a keyword matched against product names (Q2/Q7). None of these strings is in a product name, so `200 []`. No data from outside the products table.
- Actual: steps 1, 2, 4 → `200` with all 5 products (filter bypassed; after step 4 the table is still intact). Step 3 → `200` with 7 items, 2 of which are user accounts mapped into product fields (`name` = email, `price` = plain-text password, `description` = role).
- GitHub Issue: [kqanGit/eshop-sut#178](https://github.com/kqanGit/eshop-sut/issues/178)

## BUG-API1-02 — [API1][FR-05] `500` + SQLite error leaked when `search` contains `'` or `%00`
- Linked TC: TC-API1-DP-13, TC-API1-EXT-05 · Severity: High
- Steps to reproduce: `GET /api/products?search=%27` · `GET /api/products?search=%00`
- Expected: `200 []`; never `5xx`; no internal error text (A1, A6, O5).
- Actual: `500`, HTML body `<h1>Database Error</h1><p>SQLITE_ERROR: unrecognized token: "'"</p>` (and `"'%"` for `%00`).
- GitHub Issue: [kqanGit/eshop-sut#179](https://github.com/kqanGit/eshop-sut/issues/179)

## BUG-API1-03 — [API1][FR-05] `%` and `_` in `search` act as wildcards
- Linked TC: TC-API1-DP-11, TC-API1-DP-12 · Severity: Low
- Steps to reproduce: `GET /api/products?search=%25` · `GET /api/products?search=_`
- Expected: `200 []` — Assumption A6, characters are matched literally; no product name contains `%` or `_`.
- Actual: `200` with all 5 products.
- GitHub Issue: [kqanGit/eshop-sut#180](https://github.com/kqanGit/eshop-sut/issues/180)

## Failures closed as spec ambiguity (not bugs) — tester, CHECKPOINT 8
| TC | Assumption | Actual |
|---|---|---|
| DP-05 `?search=` | A4: empty keyword → `[]` | `200`, all 5 products |
| DP-18 `?foo=bar` | A11b: unknown parameter → `400` | `200`, all 5 products |
| DP-19 `?Search=MacBook` | A11b | `200`, all 5 products |
| DP-20 `?search=MacBook&search=iPhone` | A10: repeated parameter → `400` | `200 []` |
| DP-21 `?search[]=Pro` | A10 | `200`, all 5 products |
| EXT-04 `?search=%E0%A4%A` | A10: malformed encoding → `400` | `200 []` |

The spec does not define these inputs; the behaviour is recorded for the report and as questions for the spec owner.

## Test fixed after execution — tester, CHECKPOINT 8
- BVA-06 (100 000-char keyword): run 1 got no HTTP response (`ECONNRESET`, the server closed the connection; with 20 000 chars it answers `431`). Verdict: test wrong — the oracle now also accepts "connection closed" and checks the next request still succeeds. Run 2: Pass.
