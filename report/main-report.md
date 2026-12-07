# HW06 – API Testing on EShop · Main Report

| | |
|---|---|
| Student | Bùi Minh Quân – **23120337** |
| Group | Nhóm 09 – Quang · Phúc · Quân |
| Course | Software Testing – HCMUS |
| SUT | EShop (https://github.com/ttbhanh/eshop-sut), backend `http://localhost:3000` |
| Period | |
| Repository | `<public GitHub link>` |
| AI | Claude (`claude-opus-5-5`) with Agent Skill `api-test-design` |

> PDF này được chấm, nên mỗi mục phải chứa **nội dung** (copy từ `apis/API*/`), không chỉ link.

## 1. Overview

### 1.1 Scope
| Pool | API | Feature | Folder |
|---|---|---|---|
| A | `GET /api/products` | FR-05 | `apis/API1-GET-products/` |
| B | `POST /api/cart` | FR-07 | `apis/API2-POST-cart/` |
| C | `DELETE /api/admin/users/:id` | FR-19 | `apis/API3-DELETE-admin-users/` |

### 1.2 Method
<!-- Pipeline của skill api-test-design: analysis (I/O, partitions, BVA, state, security/schema) → AI generation → audit → extension → Postman/Newman → bugs -->

### 1.3 Environment
| Item | Value |
|---|---|
| OS | |
| Node / Newman / htmlextra | |
| Postman | |
| Backend | `http://localhost:3000` (restart = reseed) |
| Accounts | admin@eshop.com · test@eshop.com |

## 2. API 1 – `GET /api/products` (FR-05)
### 2.1 Analysis (inputs, partitions, BVA, state, security & schema)
### 2.2 AI-generated test cases
### 2.3 Audit (VALID / INVALID / INCOMPLETE)
### 2.4 Extension – cases the AI missed and why
### 2.5 Execution (Newman)
### 2.6 Bugs

## 3. API 2 – `POST /api/cart` (FR-07)
### 3.1 Analysis
### 3.2 AI-generated test cases
### 3.3 Audit
### 3.4 Extension
### 3.5 Execution
### 3.6 Bugs

## 4. API 3 – `DELETE /api/admin/users/:id` (FR-19)
### 4.1 Analysis
### 4.2 AI-generated test cases
### 4.3 Audit
### 4.4 Extension
### 4.5 Execution
### 4.6 Bugs

## 5. Postman features used
| Feature | Used? | Where / how | Evidence |
|---|---|---|---|
| Workspace | | | |
| Collection + folders | ✔ | `postman/HW06-EShop.postman_collection.json` | |
| Environment | ✔ | `postman/local.postman_environment.json` | |
| Collection / environment variables | ✔ | `baseUrl`, `studentId`, `userToken`, `adminToken`, `tempUserId`… | |
| Collection-level pre-request script (`X-Student-Id`, auth modes) | ✔ | Collection → Scripts | Console screenshot |
| Test scripts (assertions, `jsonSchema`) | ✔ | | |
| Collection Runner + data file (CSV) | ✔ | `postman/data/api*.csv` | |
| Newman CLI + htmlextra reporter | ✔ | `tools/run-tests.js` | `reports/newman/` |
| Mock server | | | |
| Monitor | | | |
| Other (e.g. Postman Flows, documentation, fork) | | | |

## 6. Anti-cheat evidence
- Console `X-Student-Id`: ![console](../reports/screenshots/postman-console-x-student-id.png)
- Newman hostname `localhost`: link/ảnh từ `reports/newman/`

## 7. CI/CD
Tóm tắt + link sang `reports/ci-cd-report.md` (passing run, failing run).

## 8. Bug summary
| Bug | API | Title | Severity | Linked TC | GitHub Issue |
|---|---|---|---|---|---|

Ảnh trang GitHub Issues: `report/github-issues-screenshots/`

## 9. Test summary
| API | Generated (AI) | VALID | INVALID | INCOMPLETE | Added (human) | Executed | Passed | Failed | Not executed | Bugs |
|---|---|---|---|---|---|---|---|---|---|---|

## 10. Agent Skill – AI-driven API test generator
- Diagram (self-drawn): `agent-skill/diagram.png`
- Pseudocode: `agent-skill/pseudocode.md`
- Skill: `skills/api-test-design/SKILL.md`
- Demo video: `<YouTube link>`

## 11. AI audit summary & AI critique
Xem `ai/audit-report.md`, `ai/critique.md`.

## 12. Limitations

## 13. References
- ISTQB CTFL Syllabus v4.0 – test techniques (EP, BVA, state transition testing)
- OWASP API Security Top 10 (2023)
- EShop SRS (`README.md`) and `api_specification.md`
- Course slides: Domain Testing, Writing Effective Test Cases (AI-First), API Testing
