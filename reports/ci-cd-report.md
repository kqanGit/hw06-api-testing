# CI/CD Report – Newman in GitHub Actions

## 1. Pipeline configuration
- File: `.github/workflows/api-tests.yml`
- Trigger: `push`, `pull_request`, `workflow_dispatch`
- Steps:
  1. Checkout this repo
  2. Checkout the SUT `ttbhanh/eshop-sut` into `sut/`
  3. Setup Node 20, `npm ci` for the backend and for this repo
  4. Start the backend (`node server.js`) in the background and wait until `GET /api/products` responds on `localhost:3000`
  5. `node tools/run-tests.js ci` → Newman runs folders `00-Setup` + `CI-Smoke` with `X-Student-Id` from the repository variable `STUDENT_ID`
  6. Upload `reports/newman/` as a build artifact (always, even on failure)
- Exit code: Newman returns non-zero when an assertion fails → the job is red.

## 2. Run 1 – all API test cases passing
- Commit: `<sha + link>`
- Run: `<link>`
- What is in `CI-Smoke` at this commit:
- Screenshot: ![ci-pass](screenshots/ci-pass.png)

## 3. Run 2 – one test case failing
- Commit: `<sha + link>` (what changed: e.g. added TC `<id>` that exposes bug `<id>`)
- Run: `<link>`
- Failing assertion:
- Screenshot: ![ci-fail](screenshots/ci-fail.png)
