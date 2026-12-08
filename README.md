# HW06 – API Testing on EShop

| | |
|---|---|
| Student | Bùi Minh Quân – **23120337** |
| Group | Nhóm 09 – Quang · Phúc · Quân |
| SUT | EShop – https://github.com/ttbhanh/eshop-sut (backend `http://localhost:3000`) |
| Tools | Postman + Newman (htmlextra), GitHub Actions, Claude + Agent Skill `api-test-design` |
| GitHub repo | https://github.com/kqanGit/hw06-api-testing |
| GitHub Issues | https://github.com/kqanGit/eshop-sut/issues (mine: #178–#180, #191–#201; linked existing: #162, #188) |

## Selected APIs (không trùng với thành viên khác)

| Pool | API | Feature | Folder |
|---|---|---|---|
| A | `GET /api/products` | FR-05 Product listing & search | `apis/API1-GET-products/` |
| B | `POST /api/cart` | FR-07 Shopping cart | `apis/API2-POST-cart/` |
| C | `DELETE /api/admin/users/:id` | FR-19 User management | `apis/API3-DELETE-admin-users/` |

## Self-assessment

| No. | Criteria | Grade | Self-assessed |
|---|---|---|---|
| 1 | API 1 — full pipeline (generate + audit + extend + execute + bugs) | 30 | 30 |
| 2 | API 2 — full pipeline | 30 | 30 |
| 3 | API 3 — full pipeline | 30 | 30 |
| 4 | Agent Skills (AI-driven test generator) | 10 | 10 |
| | **Total** | **100** | **100** |

## Test summary report

- Number of APIs: 3
- Numbers are computed from `apis/*/test-cases.csv` (see `testcases/HW06_TestCases.xlsx` → Summary). Executed = Passed + Failed.

| API | Generated (AI) | AI VALID / INVALID / INCOMPLETE | Added (human) | Executed | Passed | Failed | Not executed | Bugs |
|---|---|---|---|---|---|---|---|---|
| API1 `GET /api/products` | 45 | 32 / 1 / 12 | 5 | 54 | 40 | 14 | 0 | 3 |
| API2 `POST /api/cart` | 67 | 56 / 3 / 8 | 5 | 69 | 16 | 53 | 0 | 8 |
| API3 `DELETE /api/admin/users/:id` | 51 | 39 / 7 / 5 | 5 | 51 | 18 | 33 | 1 (Blocked) | 6 |
| **Total** | **163** | **127 / 11 / 25** | **15** | **174** | **74** | **100** | **1** | **17 (16 distinct root causes)** |

Executed also includes 12 `Audit-fix` rows (API1 8, API3 4). "Failed" includes 10 failures closed as spec ambiguity (API1 6, API2 3, API3 1). BUG-API2-07 and BUG-API3-06 are the same defect (#188).

## Links

- Newman HTML reports: `reports/newman/`
- CI/CD report: `reports/ci-cd-report.md` · passing run: https://github.com/kqanGit/hw06-api-testing/actions/runs/47975727462 · failing run: https://github.com/kqanGit/hw06-api-testing/actions/runs/47975838330
- Agent Skill demo video: https://youtu.be/00sYvMkAD8g

## Contents

| Path | Nội dung |
|---|---|
| `report/main-report.md` (+ PDF) | Main report: API-testing report, Postman features, bug summary, AI audit summary |
| `apis/API*/` | Analysis, test cases (CSV), audit, extension, bugs cho từng API |
| `testcases/HW06_TestCases.xlsx` | Excel test cases + Summary (build bằng `python testcases/build_excel.py`) |
| `postman/` | Collection `.json`, environment, data files |
| `reports/newman/` | Newman HTML/JSON reports |
| `reports/ci-cd-report.md` | CI/CD report |
| `reports/ci-screenshots/`, `reports/screenshots/` | CI runs; Postman console `X-Student-Id` |
| `screenshots/API1-3/` | Evidence of failed test cases (attached to the issues) |
| `report/github-issues-screenshots/` | Ảnh trang GitHub Issues |
| `agent-skill/` | Sơ đồ (tự vẽ) + pseudocode của AI test generator |
| `skills/api-test-design/` | Agent Skill |
| `ai/` | AI Audit Report, AI Critique (MD + PDF) |
| `.github/workflows/api-tests.yml` | CI pipeline |
| `git-commit-log.txt` | Git commit log |

## How to run

```powershell
npm install
tools\restart-sut.bat
node tools/run-tests.js all
```

`node tools/run-tests.js api1|api2|api3|ci|all` · Student ID mặc định lấy từ `postman/local.postman_environment.json`, có thể ghi đè bằng biến môi trường `STUDENT_ID`.
