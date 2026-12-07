# HW06 – API Testing on EShop

| | |
|---|---|
| Student | Bùi Minh Quân – **23120337** |
| Group | Nhóm 09 – Quang · Phúc · Quân |
| SUT | EShop – https://github.com/ttbhanh/eshop-sut (backend `http://localhost:3000`) |
| Tools | Postman + Newman (htmlextra), GitHub Actions, Claude + Agent Skill `api-test-design` |
| GitHub repo | `<link repo public của bạn>` |
| GitHub Issues | `<link trang Issues>` |

## Selected APIs (không trùng với thành viên khác)

| Pool | API | Feature | Folder |
|---|---|---|---|
| A | `GET /api/products` | FR-05 Product listing & search | `apis/API1-GET-products/` |
| B | `POST /api/cart` | FR-07 Shopping cart | `apis/API2-POST-cart/` |
| C | `DELETE /api/admin/users/:id` | FR-19 User management | `apis/API3-DELETE-admin-users/` |

## Self-assessment

| No. | Criteria | Grade | Self-assessed |
|---|---|---|---|
| 1 | API 1 — full pipeline (generate + audit + extend + execute + bugs) | 30 | |
| 2 | API 2 — full pipeline | 30 | |
| 3 | API 3 — full pipeline | 30 | |
| 4 | Agent Skills (AI-driven test generator) | 10 | |
| | **Total** | **100** | |

## Test summary report

- Number of APIs: 3
- Numbers are computed from `apis/*/test-cases.csv` (see `testcases/HW06_TestCases.xlsx` → Summary). Executed = Passed + Failed.

| API | Generated (AI) | AI VALID / INVALID / INCOMPLETE | Added (human) | Executed | Passed | Failed | Not executed | Bugs |
|---|---|---|---|---|---|---|---|---|
| API1 `GET /api/products` | | | | | | | | |
| API2 `POST /api/cart` | | | | | | | | |
| API3 `DELETE /api/admin/users/:id` | | | | | | | | |
| **Total** | | | | | | | | |

## Links

- Newman HTML reports: `reports/newman/`
- CI/CD report: `reports/ci-cd-report.md` · passing run: `<link>` · failing run: `<link>`
- Agent Skill demo video (optional): `<YouTube link>`

## Contents

| Path | Nội dung |
|---|---|
| `report/main-report.md` (+ PDF) | Main report: API-testing report, Postman features, bug summary, AI audit summary |
| `apis/API*/` | Analysis, test cases (CSV), audit, extension, bugs cho từng API |
| `testcases/HW06_TestCases.xlsx` | Excel test cases + Summary (build bằng `python testcases/build_excel.py`) |
| `postman/` | Collection `.json`, environment, data files |
| `reports/newman/` | Newman HTML/JSON reports |
| `reports/ci-cd-report.md` | CI/CD report |
| `reports/screenshots/` | Console `X-Student-Id`, CI runs |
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
