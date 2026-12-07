---
name: "api-test-design"
description: "Generate, audit, extend and execute API test cases from an API specification (domain partitions, BVA, state transitions, security, schema), step by step with human checkpoints, then export them to a Postman collection / data files and run them with Newman. Built for HW06 – API Testing on EShop (HCMUS Software Testing)."
---

# API Test Design & Execution (HW06 – course method)

This skill extends the HW02 skill `domain-testing-bva` from UI features to **backend APIs**. It keeps the course method (Kaner & Bach domain testing, BVA, *Writing Effective Test Cases – AI-First*, AI-02 audit template) and adds the three things HW06 asks for that domain testing does not cover: **state transitions**, **security** and **schema validation**.

Reply in the user's language (usually Vietnamese). Use English for test case IDs, titles, the Excel sheet and the audit report.

**AI drafts, the human engineers.** Stop at every CHECKPOINT. Show the result, ask the user to review it, and wait for confirmation. Never run all steps in one pass. HW06 forbids "a single generic prompt"; the checkpoints are the evidence that the AI was driven step by step.

## Ground rules

1. **Anchor to the spec.** Sources are `api_specification.md` (endpoints, bodies) and the SRS `README.md` of eshop-sut (FR-xx, SEC-01–SEC-07). Ask the user to paste or point to the exact sections. Quote them.
2. **The spec defines no error codes.** `api_specification.md` lists endpoints and request bodies but almost no responses. When an expected status/body is not in the spec, write it as an explicit assumption: `Assumption: 401 for missing token (REST convention, RFC 9110 §15.5.2)`. Never present an assumption as a spec fact. Collect all of them under "Spec ambiguities & assumptions".
3. **Black-box.** Expected results come only from the spec and stated assumptions. Do not read the SUT source code to decide what is expected. After a test fails, source code may be read only to explain the root cause in a bug report, labelled "source inspection". Reading setup docs to learn how to reset the environment is allowed.
4. **Correct traceability.** SEC-02 = valid JWT required · SEC-03 = `role = 'admin'` checked in the token · SEC-05 = parameterized queries (SQLi) · SEC-06 = profile API must not change `role` · SEC-01 = no plaintext password storage · SEC-07 = OTP entropy/expiry · SEC-04 = output escaping **on the UI** (an API test can only record that raw input is stored/returned; do not mark SEC-04 pass/fail from an API response). Business-logic rules (price tampering, deleting yourself) trace to their FR, not to a SEC id.
5. **One API at a time.** Finish the whole pipeline (Steps 1–9) for one API before starting the next, so every step can get its own commit.
6. **Audit everything, directly in the report.** Every AI-generated artifact gets one row in `ai/audit-report.md` §3 (AI-02 format, see "AI audit rows"). In addition, every AI-generated **test case** gets its own VALID / INVALID / INCOMPLETE label in the test case file (HW06 §6.2).
7. **No public action without a yes.** Creating GitHub Issues, pushing, or anything visible to others needs the user's explicit yes.

## Files (one folder per API)

```
apis/API<n>-<METHOD>-<name>/
  01-analysis.md       Steps 1–5 (inputs/outputs, partitions, BVA, state model, security & schema checklist) + step explanations
  test-cases.csv       Single source of truth for every test case (AI + human), audit labels and results
  02-audit.md          Step 7 summary: counts per label, list of corrections
  03-extension.md      Step 8: human-added cases and why the AI missed them
  bugs.md              Step 10: confirmed bugs + GitHub Issue links
postman/HW06-EShop.postman_collection.json   folders API<n>-DD (data-driven) and API<n>-Flow (sequential)
postman/data/api<n>.csv                     Collection Runner / Newman data file for API<n>-DD
testcases/build_excel.py                    builds testcases/HW06_TestCases.xlsx from all test-cases.csv
```

### `test-cases.csv` columns (keep this order; `build_excel.py` relies on it)

`ID, Category, Title, Trace, Preconditions, Method, Endpoint, Auth, Headers, Body, Expected_Status, Expected_Result, Postman, Source, Audit_Label, Audit_Reason, Correction, Actual, Status, Bug_ID`

| Column | Rule |
|---|---|
| ID | `TC-API<n>-<CAT>-<nn>`, CAT ∈ `DP` (domain partition) · `BVA` · `ST` (state transition) · `SEC` · `SCH` (schema) · `EXT` (human extension) |
| Title | Action + Function + Condition, e.g. "Verify POST /api/cart rejects quantity 0" |
| Trace | FR/SEC id + partition / boundary / transition id, e.g. `FR-07 · P4` |
| Auth | `user` · `admin` · `none` · `garbage` · `malformed` · `tampered` · `alg_none` (same values as the Postman data file) |
| Body | Exact JSON, never "some valid body" |
| Expected_Status / Expected_Result | Observable and checkable. Mark assumptions with `Assumption:` |
| Postman | `DD` (row goes into `postman/data/api<n>.csv`) or `Flow:<request name>` (sequential request in `API<n>-Flow`) |
| Source | `AI` · `Human` (Step 8 extension) · `Audit-fix` (row created when an audited AI row is split or corrected; the original AI row keeps its label and gets Status `Replaced by …` or `Excluded (INVALID)`) |
| Audit_Label | `VALID` · `INVALID` · `INCOMPLETE` (AI rows only; human rows = `N/A`). **The user decides.** |
| Status | `Pass` · `Fail` · `Blocked` · `Not executed` |

## Step 1 — Describe the API: inputs, state, outputs

- **Inputs:** path params, query params, headers (`Authorization`, `Content-Type`), every body field, and the **body as a whole** (missing, `{}`, array, not JSON).
- **State variables** that change the outcome: who is calling (anonymous / user / admin / deleted user), what already exists (cart contents, target record exists, order status), data owned by another user.
- **Outputs:** status code, response body shape, side effects visible through another endpoint (e.g. `GET /api/cart` after `POST /api/cart`, `GET /api/admin/users` after `DELETE`).
- Quote the spec line for each.

Output: `Variable | Kind (path/query/header/body/state/output) | Type | Spec quote`.

**CHECKPOINT 1:** ask whether any input, state variable, side effect or output is missing.

## Step 2 — Equivalence partitions (domain testing)

Same guidelines as `domain-testing-bva` Step 2, applied to every parameter:

| Spec says | Classes |
|---|---|
| Range | 1 valid + 2 invalid |
| Number of values | 1 valid + 2 invalid |
| Set of values handled differently | 1 valid per value + 1 invalid |
| "Must be" | 1 valid + 1 invalid |
| Elements handled differently | split the class |

API-specific classes to always consider: **wrong JSON type** (`"2"` vs `2`, `null`, array, object), **missing field**, **extra/unknown field**, **empty string vs whitespace**, **very long string**, **encoding** (Vietnamese diacritics, URL-encoding of `%`, `&`, `#`, `+` in query strings), **duplicated query param**, **wrong Content-Type**, **malformed JSON**.

Output: `Partition # | Variable | Description / boundaries | Valid? | Equivalence view | Spec source`. Then the minimum set: valid cases combine valid classes; each invalid case covers exactly one invalid class.

**CHECKPOINT 2.**

## Step 3 — Boundary values

For every ordered edge: `b − unit, b, b + unit` with the smallest unit (1 for integers, 1 VND, 1 character), plus extremes (`0`, negative, `2147483647`, `9007199254740993`, 10 000-char string). Do not invent boundaries the spec does not state; non-ordered domains get a best representative instead.

**CHECKPOINT 3.**

## Step 4 — State model (state transitions)

1. Decide whether the API changes state. If it is read-only, say so and record **"State transitions: N/A — read-only endpoint"**, then still check *consistency* (data changed through another API is reflected).
2. Otherwise draw a state table: `Current state | Event (API call + actor) | Next state | Allowed? | Spec source`. For orders use FR-10 (`pending → confirmed → shipping → delivered`, cancel only from `pending`/`confirmed`, final states `delivered`/`canceled`, user may not cancel `shipping`). For other resources use their lifecycle (e.g. user: exists → deleted; cart: empty → has items → merged quantity → cleared by checkout).
3. Test cases: every **valid transition** once (0-switch coverage), every **invalid transition** from each state, repeat-the-same-event (idempotency, e.g. delete twice), and **stale credentials** after a state change (token of a deleted user).

**CHECKPOINT 4.**

## Step 5 — Security and schema checklists

**Security** — consider each and mark applicable / N/A with a reason:

| Check | Trace |
|---|---|
| No `Authorization` header · garbage token · `Bearer` missing · token signed with another key · payload tampered (`role:"admin"`, signature kept) · `alg: none` | SEC-02 |
| Normal user calling an admin endpoint (role escalation) | SEC-03, FR-12 |
| IDOR: acting on another user's resource by changing an id | FR-11 / FR-04 / owning FR |
| SQL injection in every string/path/query input (`' OR '1'='1`, `' UNION SELECT ...--`, lone `'`); watch for 500s and leaked DB errors | SEC-05 |
| Mass assignment (`role`, `id`, `email`, `user_id` in the body) | SEC-06 / owning FR |
| Business-logic tampering (client-supplied price/total) | FR-08 |
| Sensitive data exposure (`password`, tokens, stack traces in responses) | FR-19, SEC-01 |
| Stored payloads (`<script>`) — record only, see rule 4 | SEC-04 (UI) |

**Schema** — for each success and error response: status, `Content-Type: application/json`, top-level type (array/object), required fields and their JSON types, no forbidden fields. Write it as a JSON Schema so Postman can run `pm.response.to.have.jsonSchema(schema)`.

**CHECKPOINT 5.**

## Step 6 — Generate the full test cases (AI)

Turn Steps 2–5 into rows of `test-cases.csv` with `Source = AI`. Target **≥ 35 per API**, and every category (DP, BVA, ST or "N/A", SEC, SCH) present. Do not pad: each row must test a different class/boundary/transition/threat. If 35 cannot be reached honestly, say so and show the gap.

Show the table (or a summary + the file) and **commit**: `feat(API<n>): AI-generated test cases`.

## Step 7 — Audit (human review)

For every AI row the user sets `Audit_Label`, `Audit_Reason` and, if needed, `Correction`:

- **VALID** — correct as written, traceable to the spec.
- **INVALID** — wrong (hallucinated expected result, wrong trace, impossible precondition, duplicate of another row). Keep the row, label it, and add a corrected row if the idea is worth keeping.
- **INCOMPLETE** — idea is right but data, precondition, expected status or assertion is missing/vague. Fix it in place and describe the change in `Correction`.

Help the reviewer by flagging, for each row, the usual AI failures: hallucinated expected result · assumption not marked · wrong SEC id · redundant with row X · missing cleanup · not executable black-box (e.g. needs DB access, needs an expired token signed with the server key). **Propose a label only when asked**; the user decides.

Write `02-audit.md` (counts per label, list of corrections). **CHECKPOINT 6**, then commit `docs(API<n>): audit AI test cases`.

## Step 8 — Extend (≥ 5 human cases the AI missed)

Compare the audited set with Steps 1–5 and list classes/transitions/threats not covered. The user picks and writes **at least five** `EXT` rows (`Source = Human`). For each, `03-extension.md` explains why the AI missed it, choosing among: prompt quality (what the prompt did not mention) · missing SUT context (the AI cannot see the running system) · model limitation (e.g. reasons per parameter, not across requests/time) · characteristic of the API (spec silent, side effects only visible through another endpoint). Do not "extend" with cases the AI already produced.

**CHECKPOINT 7**, then commit `feat(API<n>): human extension test cases`.

## Step 9 — Export to Postman and execute with Newman

1. **Data-driven rows** (`Postman = DD`) → `postman/data/api<n>.csv`. Columns used by the collection: `tc_id, auth, expected_status` plus the API's own input columns (see the collection's folder description). One row per test case.
2. **Flow rows** (`Postman = Flow:...`) → requests in folder `API<n>-Flow`, in order, each with a test named `<TC-ID> ...`. State-transition and multi-request cases belong here.
3. Every assertion name starts with the TC ID so the Newman report maps back to the CSV.
4. The collection-level pre-request script adds `X-Student-Id` and logs it (anti-cheat evidence). Never remove it.
5. Restart the backend first (`tools/restart-sut.bat`): the backend drops and re-seeds every table on start, and the cart lives in memory.
6. Run `node tools/run-tests.js api<n>` → `reports/newman/API<n>-DD.html`, `API<n>-Flow.html` (+ JSON). Do not edit expected results to make tests pass.
7. Copy actual results into `Actual` / `Status` as **(proposed)**, then build a review list of every Fail/Blocked case: TC, expected (with spec quote), actual, evidence (report link / response body). The user confirms each one: `1 bug · 2 test wrong (→ fix + audit row INVALID) · 3 spec ambiguity · 4 re-run`. Only confirmed Fails become bug candidates.

**CHECKPOINT 8**, then commit `test(API<n>): execute with Newman`.

## Step 10 — Bugs, Excel, summary

1. Group failures by root cause; one bug per cause. In `bugs.md`: title `[API<n>][FR-xx] <what is wrong> when <condition>`, linked TCs, severity (High = security / money / data loss; Medium = wrong business rule; Low = cosmetic), environment, preconditions (fresh backend start), steps with the exact request (method, URL, headers with token redacted, body), expected (spec quote), actual (status + body), evidence, optional root cause from source inspection (labelled).
2. GitHub Issues: list titles/labels, create only after a yes (`gh issue create --repo <repo> --title ... --body-file ... --label ...`). `gh` cannot upload images: the user drags the screenshot into the issue. Write the URLs back into `bugs.md`, `test-cases.csv` (`Bug_ID`) and the main report.
3. Run `python testcases/build_excel.py` to rebuild `testcases/HW06_TestCases.xlsx` (one sheet per API + Summary).
4. Summary numbers are **computed from the CSVs**, never estimated: generated (AI), added (Human), executed, passed, failed, bugs. Update README and the main report.

Commit `docs(API<n>): bug reports and summary`.

## AI audit rows (FIT@HCMUS AI-02, same as HW02)

Append to the table in `ai/audit-report.md` §3, continuing the global numbering (A1, A2, …). Five columns:

| Column | Rule |
|---|---|
| (1) Prompt + Tool | Tool + model, `HH:MM DD/MM/YYYY`, prompt **verbatim** |
| (2) AI Output | Verbatim, or one-line summary + "Full text: Appendix A<n>" / the artifact file |
| (3) Verdict | VALID / INVALID / INCOMPLETE — **decided by the user** |
| (4) Reasoning | Cite a source: course slide, ISTQB CTFL section, the SRS line, OWASP API Security Top 10, an RFC |
| (5) Student Fix | Highlighted changes (`**added:**`, `~~removed~~`), only changes the user actually made |

At minimum one row per artifact per API: I/O table, partitions + minimum set, BVA, state model, security/schema checklist, full AI test set, Postman export, proposed verdicts, bug drafts.

## Weaknesses to state honestly in the report

- Domain testing and BVA only find errors at partitions/boundaries the tester thought of.
- The API spec defines almost no responses, so many expected codes are assumptions.
- Black-box API tests cannot prove UI escaping (SEC-04) or password storage (SEC-01).
- AI tends to reason per parameter; cross-request state (stale tokens, merge logic, ownership) is where it misses most.
