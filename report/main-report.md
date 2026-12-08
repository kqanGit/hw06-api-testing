# HW06 – API Testing on EShop · Main Report

| | |
|---|---|
| Student | Bùi Minh Quân – **23120337** |
| Group | Nhóm 09 – Quang · Phúc · Quân |
| Course | Software Testing – HCMUS |
| SUT | EShop (https://github.com/ttbhanh/eshop-sut; group fork `kqanGit/eshop-sut` @ `7dc3e0d`), backend `http://localhost:3000` |
| Period | 07/12/2026 – 08/12/2026 |
| Repository | https://github.com/kqanGit/hw06-api-testing |
| GitHub Issues | https://github.com/kqanGit/eshop-sut/issues (label `Quân` + `HW06`) |
| AI | Claude (`claude-opus-5-5`, Claude Code desktop) driven step by step with the Agent Skill `api-test-design` |

## 1. Overview

### 1.1 Scope
| Pool | API | Feature | Folder |
|---|---|---|---|
| A | `GET /api/products` | FR-05 Product listing & search | `apis/API1-GET-products/` |
| B | `POST /api/cart` | FR-07 Shopping cart | `apis/API2-POST-cart/` |
| C | `DELETE /api/admin/users/:id` | FR-19 User management | `apis/API3-DELETE-admin-users/` |

### 1.2 Method
Each API went through the same pipeline (skill `skills/api-test-design/SKILL.md`), one step per prompt, with a human checkpoint after every step and one Git commit per step:

1. **Analysis** (`01-analysis.md`): spec quotes → inputs / state / outputs → equivalence partitions + minimum set (Kaner & Bach domain testing) → boundary values → state model (0-switch coverage, repeat event, stale credentials) → security checklist (SEC-01…07, OWASP API Top 10) and JSON Schemas. Every expected status the spec does not define is written as an explicit **Assumption** and decided by the tester at the checkpoint.
2. **AI generation** (`test-cases.csv`, `Source = AI`).
3. **Audit**: every AI row labelled VALID / INVALID / INCOMPLETE with a reason; INCOMPLETE rows fixed in place or split into `Audit-fix` rows; INVALID rows excluded or merged (`02-audit.md`).
4. **Extension**: gap list → ≥ 5 human cases (`Source = Human`) + why the AI missed them (`03-extension.md`).
5. **Execution**: export to Postman (data-driven folder `API<n>-DD` + sequential folder `API<n>-Flow`), run with Newman, proposed verdicts, review of every failure by the tester (bug / test wrong / spec ambiguity / re-run).
6. **Bugs**: one bug per root cause (`bugs.md`), GitHub issue after the tester's yes; root cause read from the source **only after** a failure was confirmed (labelled "source inspection").

Black-box rule: expected results come only from `api_specification.md`, the SRS (`README.md` of eshop-sut) and the stated assumptions — never from the source code.

### 1.3 Environment
| Item | Value |
|---|---|
| OS | Windows 11 (local runs) · `ubuntu-latest` (CI) |
| Node / Newman / htmlextra | Node v24.9.0 (local), Node 20 (CI) · Newman 6.2.3 · newman-reporter-htmlextra 1.23 |
| Postman | Collection v2.1 `postman/HW06-EShop.postman_collection.json`, environment `postman/local.postman_environment.json` (runs through Newman / the Collection Runner format) |
| Backend | `http://localhost:3000`; every start drops and re-seeds the database (5 products, 3 categories, admin id 1, test user id 2); the cart lives in RAM → restart before every run (`tools/restart-sut.bat`) |
| Accounts | `admin@eshop.com` (admin) · `test@eshop.com` (user) · fresh users registered by the tests |

## 2. API 1 – `GET /api/products` (FR-05)

### 2.1 Analysis
- Spec: `GET /api/products` (+ `?search=`), FR-05 "tìm kiếm sản phẩm theo tên". Inputs: `search` (query), unknown / repeated parameters, `Authorization` (public endpoint, token must be ignored). 12 assumptions (e.g. A4 empty keyword → `[]`, A6 `%`/`_` matched literally, A10 malformed input → `400`, A11b unknown parameter → `400`).
- 27 partitions, BVA on keyword length / sub-string edges (`Q`, `Q1`, `MacBook Pro M` / `M3X`, 10 000 and 100 000 characters).
- **State transitions: N/A — read-only endpoint** (GET is safe, RFC 9110 §9.2.1). Step 4 checks consistency instead: searching does not change the list (ST-01/02) and the list follows admin create / rename / delete (ST-03…05).
- Security: SQL injection in `search` (SEC-05), sensitive data in results, token ignored. Schema: array of products with typed fields.

### 2.2 AI-generated test cases
45 AI cases (DP, BVA, ST, SEC, SCH) in `apis/API1-GET-products/test-cases.csv`.

### 2.3 Audit
| VALID | INVALID | INCOMPLETE | Total |
|---|---|---|---|
| 32 (71.1%) | 1 (2.2%) | 12 (26.7%) | 45 |

Main corrections: SCH-03 excluded (duplicate); DP-14, DP-15, DP-23 split into 7 one-request rows; DP-24 added; record-only rows given a checkable oracle; executability fixes (e.g. `search%5B%5D` encoding). → 49 executable AI cases.

### 2.4 Extension
| TC | What it tests |
|---|---|
| EXT-01 | `?search=Apple` → `[]` (word only in a description; search is by **name**) |
| EXT-02 | `?search=Phụ kiện` → `[]` (category name is not a product name) |
| EXT-03 | `?search=MacBook+Pro` → exactly MacBook Pro M3 (`+` = space) |
| EXT-04 | `?search=%E0%A4%A` → `400`, never `5xx` (malformed encoding) |
| EXT-05 | `?search=%00` → `200 []`, never `5xx` (null byte) |

Why the AI missed them (tester): "Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó". AI draft analysis: model limitation (partitioned the value, not the field it is matched against), missing SUT context (descriptions / categories not in the prompt), prompt quality (encoding classes only percent-encoded).

### 2.5 Execution
54 executed (45 DD rows + Flow), **40 Pass / 14 Fail**. Reports: `reports/newman/API1-DD.html`, `API1-Flow.html`. BVA-06 (100 000 chars) failed in run 1 because the server closed the connection; tester verdict "test wrong" → oracle accepts a closed connection + checks the server is still alive → Pass. 6 failures closed as spec ambiguity (DP-05, DP-18…21, EXT-04).

### 2.6 Bugs
| Bug | Title | Severity | Issue |
|---|---|---|---|
| BUG-API1-01 | SQL injection through `search` exposes user emails and plain-text passwords | Critical | [#178](https://github.com/kqanGit/eshop-sut/issues/178) |
| BUG-API1-02 | `500` + SQLite error leaked for `'` / `%00` in `search` | High | [#179](https://github.com/kqanGit/eshop-sut/issues/179) |
| BUG-API1-03 | `%` and `_` act as wildcards | Low | [#180](https://github.com/kqanGit/eshop-sut/issues/180) |

## 3. API 2 – `POST /api/cart` (FR-07)

### 3.1 Analysis
- Spec: body `{"id", "name", "price", "quantity"}`, token required; FR-07 "Thêm cùng một sản phẩm vào giỏ sẽ tăng số lượng, không tạo dòng mới"; FR-08 total computed by the backend, cart emptied after checkout. The effect is observed through `GET /api/cart`.
- 16 assumptions, two decided by the tester at CHECKPOINT 1: **A3 (a)** the cart must hold the catalogue name/price (client value ignored or `400`), **A11** unknown field → `400`.
- 38 partitions (auth, Content-Type, body shape, `id`, `name`, `price`, `quantity`), BVA b1–b7 (quantity 0/1/2, 2³¹−1/2³¹, catalogue id edges, price ± 1 VND), state model T1–T12 (empty → has items → merged → cleared by checkout, deleted product, deleted user), security SEC-01…09, schemas.

### 3.2 AI-generated test cases
67 AI cases.

### 3.3 Audit
| VALID | INVALID | INCOMPLETE | Total |
|---|---|---|---|
| 56 (83.6%) | 3 (4.5%) | 8 (11.9%) | 67 |

INVALID: SCH-04, SCH-05, SCH-07 (duplicates, merged into DP-28 / DP-05 / BVA-04). INCOMPLETE fixed: DP-19 and DP-26 (expected contradicted A3), BVA-01…03 (absolute quantities not repeatable → before/after comparison), ST-07 (Blocked rule), SEC-05 (two oracles mixed), SEC-08 (confounded by the checkout total). → 64 executable AI cases.

### 3.4 Extension
| TC | What it tests |
|---|---|
| EXT-01 | Merge with a tampered `price: 1` keeps the catalogue price |
| EXT-02 | `"id": "1"` must not create a second line for product 1 |
| EXT-03 | `"quantity": "3"` on a merge → `400` or 5, never `"23"` |
| EXT-04 | Duplicate JSON key `quantity` (1 then −5) never decreases the line |
| EXT-05 | `quantity: "abc"` → `400`, no `NaN` line |

Why the AI missed them: same tester sentence as API1. AI draft: per-parameter reasoning, no cross-request merge path, JavaScript coercion (string concatenation, duplicate keys) not in the prompt.

### 3.5 Execution
69 executed, **16 Pass / 53 Fail** (run 3, 07/12; runs 1–2 exposed bugs in the AI's own test script — null cart entries, `NaN` sums — fixed before run 3). SCH-02: tester verdict "test wrong" (ran on a cart polluted by earlier rows) → moved to a fresh user, re-run 08/12: Pass (`reports/newman/API2-SCH-02-rerun.html`). SEC-01/03/04 (`403` instead of `401`): spec ambiguity. SEC-08 passed but is inconclusive (checkout trusts the client total).

### 3.6 Bugs
| Bug | Title | Severity | Issue |
|---|---|---|---|
| BUG-API2-01 | `quantity` not validated — duplicate key drives the total to −3 | High | [#196](https://github.com/kqanGit/eshop-sut/issues/196) |
| BUG-API2-02 | Unknown / wrong-type / deleted product ids are added | Medium | [#197](https://github.com/kqanGit/eshop-sut/issues/197) |
| BUG-API2-03 | Body not validated (Content-Type, empty, array, unknown field) | Medium | [#198](https://github.com/kqanGit/eshop-sut/issues/198) |
| BUG-API2-04 | Client `name` / `price` stored instead of the catalogue values | High | [#199](https://github.com/kqanGit/eshop-sut/issues/199) |
| BUG-API2-05 | Same product creates a new line instead of increasing the quantity | Medium | [#200](https://github.com/kqanGit/eshop-sut/issues/200) |
| BUG-API2-06 | Cart not emptied after checkout | Medium | [#162](https://github.com/kqanGit/eshop-sut/issues/162) (existing) |
| BUG-API2-07 | Token of a deleted user still adds to a cart | High | [#188](https://github.com/kqanGit/eshop-sut/issues/188) (existing) |
| BUG-API2-08 | Malformed JSON → HTML `400` with stack trace and server path | Medium | [#201](https://github.com/kqanGit/eshop-sut/issues/201) |

Root cause (source inspection, after confirmation): the handler is `userCarts[userId].push(req.body)` — no validation, no catalogue lookup, no merge; checkout never resets the cart.

## 4. API 3 – `DELETE /api/admin/users/:id` (FR-19)

### 4.1 Analysis
- Spec: admin-only (`Authorization: Bearer <token>` + admin role, §6 / FR-12 / SEC-03); FR-19 "ngoại trừ không được xóa chính tài khoản đang đăng nhập". No response defined → 18 assumptions; Q-A…Q-G decided by the tester (missing id → `404`; malformed id → `400`/`404`; self-delete → `400`/`403`; another admin may be deleted; orders / re-registration / leading zero → record only). Oracle: `GET /api/admin/users` before / after (user count + target listed).
- 16 partitions + minimum set M1–M14; BVA b1–b5 (id 0/1, highest id N / N+1, 2³¹−1, 2³¹, 2⁵³+1, 1 000 digits, representations of a valid id); state model U0 / U1 / U2 / A with T1–T11 (delete twice, login after delete, stale token, user with orders, re-register, id reuse); security SEC-01…10 (bad tokens incl. role-tampered / `alg:none` / other key, user self-delete, path variants, SQL injection with a mass-deletion oracle); schemas for success, error and the users list.

### 4.2 AI-generated test cases
51 AI cases (DP 14, BVA 14, ST 8, SEC 10, SCH 5).

### 4.3 Audit
| VALID | INVALID | INCOMPLETE | Total |
|---|---|---|---|
| 39 (76.5%) | 7 (13.7%) | 5 (9.8%) | 51 |

INVALID: DP-02 (no API can create a second admin → kept as **Blocked**), BVA-02 / ST-01 / ST-05 (duplicates), SCH-02/03/04 (merged into DP rows). INCOMPLETE: BVA-01 (missing cleanup), BVA-07 (vague data), ST-06 (setup not executable), SEC-09 / SEC-10 (two requests in one DD row → split into 4 `Audit-fix` rows). The typical AI failure here was redundancy across steps, not hallucinated expectations. → 46 executable AI cases.

### 4.4 Extension
| TC | What it tests |
|---|---|
| EXT-01 | Stale token of a deleted user on `PUT /api/users/me` → `401`/`403` |
| EXT-02 | Deleting X leaves Y's orders identical (`my-orders`, `admin/orders`) |
| EXT-03 | `%23`, `%3F`, `{X}%2F..`, `*` in `:id` → `400`/`404`, nobody deleted |
| EXT-04 | A user registered after a deletion never inherits the deleted user's cart |
| EXT-05 | `forgot-password` / `reset-password` cannot bring a deleted account back |

Why the AI missed them: same tester sentence. AI draft: one representative per transition (read path only), spec silent on cascade → whole side effect made record-only, special characters only as SQL characters, cross-API state (RAM cart, password reset) outside the endpoint.

### 4.5 Execution
51 executed, **18 Pass / 33 Fail**, DP-02 Blocked (run 3, 08/12). Run 1: the self-delete was accepted mid-run and broke the following Flow cases → DP-03 / BVA-01 moved last. Run 2: Newman cast `0`, `9007199254740993` and the 1 000-digit id to numbers → data values prefixed with `p:`. SEC-01 (`403` for a garbage token): spec ambiguity. Passing security cases: tampered / `alg:none` / other-key tokens rejected, SQL injection never executed, deleted users cannot log in, ids not reused, reset of a deleted email refused.

### 4.6 Bugs
| Bug | Title | Severity | Issue |
|---|---|---|---|
| BUG-API3-01 | A normal user can delete any account (role not checked) | Critical | [#191](https://github.com/kqanGit/eshop-sut/issues/191) |
| BUG-API3-02 | An admin can delete their own account and is locked out | High | [#192](https://github.com/kqanGit/eshop-sut/issues/192) |
| BUG-API3-03 | `200 "User deleted"` for an id that does not exist | Medium | [#193](https://github.com/kqanGit/eshop-sut/issues/193) |
| BUG-API3-04 | Malformed `:id` not rejected | Low | [#194](https://github.com/kqanGit/eshop-sut/issues/194) |
| BUG-API3-05 | `5.0`, `+5`, `5e0`, ` 5` delete user 5 | Low | [#195](https://github.com/kqanGit/eshop-sut/issues/195) |
| BUG-API3-06 | Token of a deleted user still accepted | High | [#188](https://github.com/kqanGit/eshop-sut/issues/188) (existing; same cause as BUG-API2-07) |

Root cause (source inspection, after confirmation): the route only has `authenticateToken` (signature check, no role check, no "user still exists" check); the handler never compares the target with the caller and always answers `{"message":"User deleted"}`.

## 5. Postman features used
| Feature | Used? | Where / how | Evidence |
|---|---|---|---|
| Workspace | ✘ | Not used — the collection is versioned as JSON in Git instead of a Postman cloud workspace | — |
| Collection + folders | ✔ | `00-Setup`, `API<n>-DD`, `API<n>-Flow` with folder descriptions (documentation of every data column) | `postman/HW06-EShop.postman_collection.json` |
| Environment | ✔ | `baseUrl`, `studentId`, accounts, tokens (`type: secret`) | `postman/local.postman_environment.json` |
| Collection / environment / local variables | ✔ | `studentId` (collection), `adminToken`, `userToken`, `catalogue`, `baselineNames` (environment), `targetPath`, `mainPath` (local, set in scripts) | collection JSON |
| Collection-level pre-request script | ✔ | Adds and logs `X-Student-Id`; converts `X-Auth-Mode` (user, admin, none, garbage, malformed, malformed_admin, tampered, alg_none, wrongkey) into an `Authorization` header; builds forged JWTs with the built-in `crypto-js` | console log in every report |
| Request pre-request / test scripts | ✔ | Setup and oracles with `pm.sendRequest` (register / login fresh users, before / after snapshots of `GET /api/cart` and `GET /api/admin/users`) | Newman reports |
| Assertions + JSON Schema | ✔ | `pm.test`, `pm.expect`, `pm.response.to.have.jsonSchema` / `to.have.jsonSchema` | SCH cases |
| Collection Runner + data file (CSV) | ✔ | `postman/data/api1.csv` (45 rows), `api2.csv` (45), `api3.csv` (32), `postman/data/ci/*.csv` | DD reports (one iteration per row) |
| Newman CLI (library) + reporters | ✔ | `tools/run-tests.js` with `cli`, `htmlextra` (console logs included), `json`; folder / request selection for the CI suite | `reports/newman/` |
| CI (Newman in GitHub Actions) | ✔ | `.github/workflows/api-tests.yml` | `reports/ci-cd-report.md` |
| Mock server | ✘ | Not used (the real SUT runs locally and in CI) | — |
| Monitor | ✘ | Not used (needs a Postman cloud workspace; GitHub Actions plays this role) | — |

## 6. Anti-cheat evidence
- `X-Student-Id: 23120337` is set by the collection pre-request script on every request and logged as `X-Student-Id: 23120337 | <METHOD> <url>`. It is visible in the "Console logs" panel of every htmlextra report (e.g. `screenshots/API3/API3-DP-12.png`, `screenshots/API2/*.png`) and in the CI job log (`reports/ci-screenshots/run-pass-newman-excerpt.txt`).
- Postman console screenshot (Postman Desktop 12.40, request `00-Setup / Login admin`): `reports/screenshots/postman-console-x-student-id.png` — the console shows `X-Student-Id: 23120337 | POST http://localhost:3000/api/login`, then `POST http://localhost:3000/api/login 200`. The first red line is a send made before the `HW06 local` environment was selected (`{{baseUrl}}` unresolved).

  ![Postman console](../reports/screenshots/postman-console-x-student-id.png)
- Newman hostname: `localhost:3000` in every request (local and CI).

## 7. CI/CD
Newman runs in GitHub Actions on every push (`.github/workflows/api-tests.yml`): checkout of this repo and of the SUT (pinned commit), backend started fresh, `node tools/run-tests.js ci`, reports uploaded as an artifact. The CI suite is the regression set of all 73 passing test cases (TC-API1-BVA-06 excluded, see the report).

| Sample | Commit | Run | Result |
|---|---|---|---|
| All passing | [`6f85312`](https://github.com/kqanGit/hw06-api-testing/commit/6f853120fe59863cfefd8fab1652a242abec215a) | [run 47975727462](https://github.com/kqanGit/hw06-api-testing/actions/runs/47975727462) | success, 0 failures |
| One failing | [`7bbd6e5`](https://github.com/kqanGit/hw06-api-testing/commit/7bbd6e56b1d18dc4bcabd31d34d96ceacde4150b) | [run 47975838330](https://github.com/kqanGit/hw06-api-testing/actions/runs/47975838330) | failure, only TC-API3-DP-12 (bug #191) |

Details and screenshots: [`reports/ci-cd-report.md`](../reports/ci-cd-report.md).

## 8. Bug summary
17 bug entries, **16 distinct root causes** (BUG-API2-07 and BUG-API3-06 are the same defect, issue #188). 14 issues filed by me (#178–#180, #191–#201); 2 already existed in the group tracker and were linked instead of re-filed (#162, #188).

| Severity | Bugs |
|---|---|
| Critical | BUG-API1-01 (#178), BUG-API3-01 (#191) |
| High | BUG-API1-02 (#179), BUG-API2-01 (#196), BUG-API2-04 (#199), BUG-API2-07 / BUG-API3-06 (#188), BUG-API3-02 (#192) |
| Medium | BUG-API2-02 (#197), BUG-API2-03 (#198), BUG-API2-05 (#200), BUG-API2-06 (#162), BUG-API2-08 (#201), BUG-API3-03 (#193) |
| Low | BUG-API1-03 (#180), BUG-API3-04 (#194), BUG-API3-05 (#195) |

Screenshots of the failed cases: `screenshots/API1/`, `screenshots/API2/`, `screenshots/API3/` (attached to the issues). Screenshots of the GitHub Issues page: `report/github-issues-screenshots/`.

## 9. Test summary
Numbers computed from `apis/*/test-cases.csv` (`testcases/HW06_TestCases.xlsx` → Summary). Executed = Passed + Failed. "Failed" includes failures closed as spec ambiguity (API1 6, API2 3, API3 1).

| API | Generated (AI) | VALID | INVALID | INCOMPLETE | Audit-fix rows | Added (human) | Executed | Passed | Failed | Not executed | Bugs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| API1 `GET /api/products` | 45 | 32 | 1 | 12 | 8 | 5 | 54 | 40 | 14 | 0 | 3 |
| API2 `POST /api/cart` | 67 | 56 | 3 | 8 | 0 | 5 | 69 | 16 | 53 | 0 | 8 |
| API3 `DELETE /api/admin/users/:id` | 51 | 39 | 7 | 5 | 4 | 5 | 51 | 18 | 33 | 1 (Blocked) | 6 |
| **Total** | **163** | **127** | **11** | **25** | **12** | **15** | **174** | **74** | **100** | **1** | **17 (16 distinct)** |

## 10. Agent Skill – AI-driven API test generator
- Diagram (self-drawn by the student, Excalidraw): `agent-skill/diagram.png`

  ![Generator diagram](../agent-skill/diagram.png)

  The spec and SRS feed five analysis processes (Input/Output/State, equivalence classes, BVA, state transitions, security checklist); the tester decides at every process before anything crosses into test cases; test cases loop back to the analysis when gaps are found.
- Pseudocode: `agent-skill/pseudocode.md`
- Implementation: the Agent Skill `skills/api-test-design/SKILL.md` — the generator used for all three APIs above: spec + SRS + endpoint in → analysis (I/O, partitions, BVA, state, security, schema) → generated test cases → human audit → extension → Postman data file / Flow requests → Newman → failure review → bug reports. Every step stops at a human checkpoint; the audit rows A1–A43 in `ai/audit-report.md` are the trace of its use.
- Demo video: https://youtu.be/00sYvMkAD8g

## 11. AI audit summary & AI critique
- `ai/audit-report.md`: 43 interactions (A1–A43), each with tool / model, date, prompt verbatim, AI output (or the artifact it produced), verdict, reasoning and student fix.
- What the audit found, in numbers: of 163 AI test cases, 11 INVALID (mostly duplicates across steps, one impossible precondition) and 25 INCOMPLETE (vague data, non-repeatable oracles, several requests in one data row, missing cleanup). The AI's own Postman scripts also had defects that only showed up in execution (API2 null / `NaN` handling, API3 run order and numeric casting).
- AI Critique: `ai/critique.md` — main point by the student, expanded with AI (audit row A46).

## 12. Limitations
- Domain testing and BVA only find defects at the partitions and boundaries that were thought of; the gap lists (Step 8) show how many classes the first AI pass missed.
- The API specification defines almost no responses, so most expected status codes are assumptions; failures such as `403` vs `401` were closed as spec ambiguity, not bugs.
- Black-box API tests cannot prove UI escaping (SEC-04) or password storage (SEC-01).
- DP-02 (deleting another admin) is not executable black-box: no API creates or promotes an admin.
- Some state (orders of a deleted user, re-registration) is recorded only, because the spec does not say what should happen.
- The AI reasons per parameter; cross-request and cross-API state (merge logic, stale tokens, RAM cart after id reuse) is where most human extensions came from.

## 13. References
- ISTQB CTFL Syllabus v4.0 – test techniques (equivalence partitioning, boundary value analysis, state transition testing)
- C. Kaner, S. Padmanabhan, D. Hoffman – *The Domain Testing Workbook*; course slides: Domain Testing, Writing Effective Test Cases (AI-First), API Testing
- OWASP API Security Top 10 (2023)
- RFC 9110 – HTTP Semantics (status codes, safe / idempotent methods, authentication scheme)
- EShop SRS (`README.md`) and `api_specification.md` of `ttbhanh/eshop-sut`
- Postman / Newman documentation; newman-reporter-htmlextra
