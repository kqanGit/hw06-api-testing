# CI/CD Report – Newman in GitHub Actions

Repository: https://github.com/kqanGit/hw06-api-testing · Workflow: [`.github/workflows/api-tests.yml`](../.github/workflows/api-tests.yml) · Actions: https://github.com/kqanGit/hw06-api-testing/actions

## 1. Pipeline configuration

| Item | Value |
|---|---|
| Trigger | `push` (every branch), `pull_request`, `workflow_dispatch` |
| Runner | `ubuntu-latest`, one job `newman` |
| SUT | `kqanGit/eshop-sut` (group fork of `ttbhanh/eshop-sut`) pinned to commit `7dc3e0d7417726872b2c58b3b7df7754c597f510` — the same commit used for the local runs |
| Steps | 1. checkout this repo · 2. checkout the SUT into `sut/` · 3. Node 20 · 4. `npm ci` in `sut/backend` · 5. start `node server.js` in the background and wait until `GET /api/products` answers (the backend drops and re-seeds the database on every start, so each run starts from the seed state) · 6. `npm ci` (Newman 6 + htmlextra) · 7. `node tools/run-tests.js ci` · 8. upload `reports/newman/` + `backend.log` as the artifact `newman-reports` (also when the job fails) |
| Environment | `STUDENT_ID` = repository variable or `23120337`; `BASE_URL = http://localhost:3000`. The collection-level pre-request script adds `X-Student-Id: 23120337` to every request and logs it (visible in the job log) |
| Pass / fail rule | `tools/run-tests.js` exits `1` if any Newman run reports a failed assertion or a request error → the job is red |

### What the CI suite contains
The full suites (`node tools/run-tests.js api1|api2|api3`) contain the test cases that expose the 16 confirmed bugs, so they are red by design. The CI suite is the **regression set**: every test case whose final status is **Pass** (taken from `apis/*/test-cases.csv`):

| Run in CI | Source | Test cases |
|---|---|---|
| `CI-API1-DD` + `CI-API1-Flow` | `postman/data/ci/api1.csv` (32 rows) + 7 Flow cases | 39 |
| `CI-API2-DD` + `CI-API2-Flow` | `postman/data/ci/api2.csv` (6 rows) + 10 Flow cases | 16 |
| `CI-API3-DD` + `CI-API3-Flow` | `postman/data/ci/api3.csv` (9 rows) + 9 Flow cases | 18 |
| **Total** | Flow requests listed in `postman/data/ci/flow-items.json` | **73** |

Excluded: TC-API1-BVA-06 (100 000-character keyword). Its oracle accepts "connection closed by the server" and passes, but Newman also counts the `ECONNRESET` as a request error, which would make every run red.

## 2. Sample run 1 — all test cases pass

| | |
|---|---|
| Commit | [`6f85312`](https://github.com/kqanGit/hw06-api-testing/commit/6f853120fe59863cfefd8fab1652a242abec215a) "ci: Newman CI suite = all passing test cases of API1-3 (expected: all green)" |
| Run | https://github.com/kqanGit/hw06-api-testing/actions/runs/47975727462 — **success**, 08/12/2026 03:03 UTC, 31 s |
| Result | 6 Newman runs, 0 failed assertions, 0 request errors (assertions: 256 + 23 + 47 + 29 + 59 + 30) |
| Evidence | ![run 1](ci-screenshots/run-pass.png) · log excerpt: [`ci-screenshots/run-pass-newman-excerpt.txt`](ci-screenshots/run-pass-newman-excerpt.txt) · artifact `newman-reports` on the run page |

## 3. Sample run 2 — exactly one test case fails

| | |
|---|---|
| Commit | [`7bbd6e5`](https://github.com/kqanGit/hw06-api-testing/commit/7bbd6e56b1d18dc4bcabd31d34d96ceacde4150b) "ci: add TC-API3-DP-12 (known bug #191) to the CI suite (expected: exactly 1 test case failing)" — adds one row to `postman/data/ci/api3.csv` |
| Run | https://github.com/kqanGit/hw06-api-testing/actions/runs/47975838330 — **failure**, 08/12/2026 03:04 UTC, 28 s |
| Result | Only `CI-API3-DD` fails, with the 2 assertions of the single test case **TC-API3-DP-12** (a normal user deletes another user): `status 403` (got `200`) and `nobody deleted` (the user was deleted). This is the known bug [kqanGit/eshop-sut#191](https://github.com/kqanGit/eshop-sut/issues/191). All other runs: 0 failures |
| Evidence | ![run 2](ci-screenshots/run-fail.png) · log excerpt: [`ci-screenshots/run-fail-newman-excerpt.txt`](ci-screenshots/run-fail-newman-excerpt.txt) |

After run 2 the extra row was reverted so that `main` is green again (see the commit after `7bbd6e5`).

## 4. Notes
- The job log of a public repository needs a GitHub sign-in to open in the browser; the two excerpts above are copied from it with `gh run view <id> --log`.
- GitHub shows a warning that the actions run on Node 24 instead of Node 20; it does not affect the tests.
- The hostname in every Newman request is `localhost:3000` (accepted by HW06 §11).
