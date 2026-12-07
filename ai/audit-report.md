# AI Audit Report – HW06 API Testing

**Declaration (HW06 §9):** I use AI tools for the following tasks, as listed in the Audit Table below.

## 1. Student Information
| Field | Value |
|---|---|
| Student name | Bùi Minh Quân |
| Student ID | 23120337 |
| Class / Cohort | |
| Assignment ID | HW06-AI – API Testing on EShop |
| Assignment date | |
| AI tool(s) used | Claude (Claude desktop app – Code, model `claude-opus-5-5`) |
| AI used | [x] Yes [ ] No |

## 2. How this report is kept
- One row per AI-generated artifact. Prompts are copied **verbatim**.
- Short outputs are pasted in column (2). Long outputs are referenced to the artifact file or to **Appendix – Verbatim AI outputs** at the end of this file.
- Columns (3)–(5) are filled by me after reviewing each artifact. Per-test-case labels (VALID / INVALID / INCOMPLETE) are in `apis/*/test-cases.csv`.

## 3. Audit Table – one row per artifact
| # | (1) Prompt + Tool | (2) AI Output | (3) Verdict | (4) Reasoning (slide / ISTQB / SRS / OWASP / RFC) | (5) Student Fix |
|---|---|---|---|---|---|
| A1 | **Claude** · HH:MM 07/12/2026 · "Học đọc hw6.md và file phân công, kiểm tra xem file phân công có chuẩn chưa" | Review of the group assignment file against HW06 + `api_specification.md`/SRS/`server.js` of eshop-sut: selection valid (1 API per pool, no overlap); risks: no state-changing API, several no-parameter GETs; wrong SEC ids; unstated expected codes; mass-assignment test would corrupt `test@eshop.com`. Full text: Appendix A1 | | | |
| A2 | **Claude** · HH:MM 07/12/2026 · "vậy thì chỉ cần update phần việc của tôi là được" | Rewrote my section of `HW06_Group_Task_Assignment.md`; Pool C changed `GET /api/admin/users` → `DELETE /api/admin/users/:id`; added oracle/assumption note, SEC corrections, state transitions for cart and user lifecycle, setup, Postman features | | | |
| A3 | **Claude** · HH:MM 07/12/2026 · "bạn đọc repo eshop để phân hay sao" | Disclosed that the AI read `api_specification.md`, `README.md` and `backend/server.js` of eshop-sut; listed which advice came from source code (in-memory cart, `role` written to DB, real response shapes) | | | *Note: source code was read only for planning; expected results in my test cases come from the spec.* |
| A4 | **Claude** · HH:MM 07/12/2026 · "cho tôi biết các công việc tôi phải làm" | Checklist of HW06 tasks: setup, 5-step pipeline × 3 APIs, Postman features, CI/CD, Agent Skill, AI audit/critique, git log, zip contents | | | |
| A5 | **Claude** · HH:MM 07/12/2026 · "bạn hãy chekc giúp tôi folder E:\just_write_some_code\Software Testing\HW2, đây là bài tập về domain testing, thì tôi nhớ tôi có làm một bộ skill cho phần này, không biết tôi có thể dùng skill đó để thiết kế test case cho api được khong" | Gap analysis of HW02 skills (`domain-testing-bva`, `test-execution-report`) vs HW06: reusable Steps 1–4, checkpoints, AI-02 audit; missing state transitions, security, schema, per-TC labels, Postman/Newman output. Corrected Step 0: restarting the backend re-seeds the DB | | | |
| A6 | **Claude** · HH:MM 07/12/2026 · "hãy tạo skill và tạo luôn folder repo cho tôi gồm các file cần thiết để tôi làm và có thể zip nó để nộp bài" | Agent Skill `skills/api-test-design/SKILL.md` (10 steps, 8 checkpoints) + repo scaffold: templates per API, Postman collection skeleton (X-Student-Id pre-request, auth modes, DD/Flow folders), Newman runner, GitHub Actions workflow, Excel builder, report templates, zip script | | | |
| A7 | **Claude** · HH:MM 07/12/2026 · "update lại phần việc của phúc giúp tôi" | Rewrote Phúc's section of `HW06_Group_Task_Assignment.md`; Pool C changed `GET /api/admin/orders` → `PUT /api/admin/orders/:id/status` (FR-10 state machine); oracle/assumption notes, SEC corrections, checkout side-effect checks. AI self-corrected one hint that leaked source-code knowledge | | | |
| A8 | **Claude** · HH:MM 07/12/2026 · "ví dụ cho tôi cách sử dụng bộ skill đi, tôi hơi quên cách để dùng skill domain testing" | How to install/invoke skills; walkthrough of the 10 steps with checkpoints for API1 | | | |
| A9 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 1. Prompts: "/api-test-design làm API1 GET /api/products" · "/api-test-design API1 GET /api/products giúp tôi" · checkpoint answers: A3 "Để là ambiguity, không assert", A4 "Trả mảng rỗng", A10 "Phải trả 400" | API1 · Step 1: 12 spec quotes (Q1–Q12), 10 ambiguities/assumptions (A1–A10), I/O table (3 inputs, 2 states, 5 outputs). Full text: `apis/API1-GET-products/01-analysis.md` §0–1 | | | |
| A10 | **Claude** · HH:MM 07/12/2026 · "bạn có thể cài skill api-test-design vào giúp tôi được không" | Copied `SKILL.md` to `~/.claude/skills/api-test-design/` (user-level skill for Claude Code) | | | |
| A11 | **Claude** · HH:MM 07/12/2026 · "ờm bạn có thể tóm tắt lại cho tôi kiến thức để làm domain testing được không, tôi bị quên rồi bạn review lại giúp tôi" | Summary of domain testing (partition guidelines, 4 views of equivalence, minimum-set rules, BVA, weaknesses) + quick review of API1 Step 2 | | | *Learning aid, not a graded artifact* |
| A12 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 2. Prompts: (continued after A9) · "ủa tại sao P6 một phần tên Pro lại là một vùng, tôi không hiểu" · "Chọn (a)" | API1 · Step 2: first draft 24 partitions + 2 output partitions, minimum set DP-01…DP-21, new assumption A11; P6 (`Pro`) was record-only. Full text: `apis/API1-GET-products/01-analysis.md` §2 | | | *After my question on P6: **changed** A3 match type ~~ambiguous~~ → Assumption "substring"; **split** P6 → P6a prefix (`MacBook`), P6b middle (`Keychron`), P6c several results (`Pro`); P2, P9 now expect exact results; **added** DP-22. Prompts "cho tôi hỏi token rác là như thế nào" · "nếu mà bình thường thì case này sẽ handle như thế nào, tôi nghĩ là bỏ qua luôn nhỉ, tại có thể middleware ko có gắn cho api get products này" · "Giữ P24": A11 split → **A11a** (invalid token ignored on a public endpoint, confirmed; P24 kept) and A11b. Prompt "Tôi nghĩ là nên trả về sai định dạng hay sao đó chứ ko nên bỏ qua": **changed** A11b ~~unknown params ignored → all products~~ → `400`; P19, P20, DP-18, DP-19 now invalid classes. Prompt "tại sao thực tế lại bỏ qua" (explanation only); CHECKPOINT 2 closed with "Ổn, sang Bước 3"* |
| A13 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 3. Prompt: "Ổn, sang Bước 3" | API1 · BVA draft: length boundaries b1 (0/1/2), b2 (name length 13/14/15), output-count b3 (1/2/3), extreme 100 000 chars → BVA-01…BVA-06; candidate class "leading/trailing spaces" raised. Full text: `apis/API1-GET-products/01-analysis.md` §3 | | | *Prompt "(b) Chỉ ghi nhận": **added** ambiguity A12, partition P25 and record-only case DP-23 (leading/trailing spaces). Prompt "Giữ BVA-02": kept BVA-02 (length 2)* |
| A14 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 4. Prompt: "Giữ BVA-02" (CHECKPOINT 3 closed) | API1 · State model: "N/A — read-only endpoint" + catalogue-consistency table (seed → add → rename → delete via admin product APIs) and 5 cases ST-01…ST-05. Full text: `apis/API1-GET-products/01-analysis.md` §4 | | | *Accepted with "Ổn, sang Bước 5"* |
| A15 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 5. Prompt: "Ổn, sang Bước 5" | API1 · Security checklist (only SQLi + error leakage applicable; others N/A with reasons), SQLi cases SEC-01…SEC-05 with a black-box oracle, success/error JSON Schemas, schema cases SCH-01…SCH-07. Full text: `apis/API1-GET-products/01-analysis.md` §5 | | | *Prompt "Giữ, sang Bước 6": kept `additionalProperties: false`* |
| A16 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 6. Prompt: "Giữ, sang Bước 6" | API1 · Full AI test set: 45 test cases (DP 23 · BVA 6 · ST 5 · SEC 5 · SCH 6) after dedup (SCH-07 merged into DP-20/21; DP-09 split with SCH-06). File: `apis/API1-GET-products/test-cases.csv`; Excel rebuilt | | | |
| A17 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 7 (audit). Prompts: "Có, làm đi" (git init + commits + AI self-flags) · "ý là chạy test xong rồi mới làm phần audit hay sao" · "đánh valid hết giúp tôi" · "Đề xuất nhãn" · "đồn ý" | API1 · AI self-flags (16 points) + proposed label and reason for all 45 AI test cases: 32 VALID · 12 INCOMPLETE · 1 INVALID, with corrections (split DP-14/15/23, DP-24 added, DP-21 encoding, BVA-06 explicit verdict, ST-03…05 assumptions, SCH-03 merged into DP-04). The AI advised against marking all VALID. Full text: `apis/API1-GET-products/02-audit.md` | | | *Labels proposed by the AI and accepted by me without edits ("đồn ý")* |
| A18 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 8 (extend). Prompts: "Có, liệt kê đi" · "oke tôi chọn 5 test đầu" | API1 · Gap list G1–G10 (`03-extension.md`); after my selection of G1–G5, drafts of EXT-01…EXT-05 (test data for G1/G2 chosen from descriptions/categories observed via the API; `Laptop` rejected because it also appears in a description) + draft "why the AI missed it" + new Assumption A13 | | | *Prompt "ghi lại giupos tôi là : Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó": **added** my own reason as the "why missed" column; AI draft analysis kept as reference* |
| A19 | **Claude** · HH:MM 07/12/2026 · Skill `api-test-design`, Step 9 (execute) + Step 10 (bugs). Prompts: "Làm Bước 9" · "newman là cái gì vậy, tôi chỉ biết postman" (explanation only) · "oke tôi đã thấy bạn hãy tạo commit và github issue" · CHECKPOINT 8 answer "Theo gợi ý (Recommended)" | API1 · Postman export: `postman/data/api1.csv` (45 DD rows), DD test script, 19 Flow requests for 9 cases, baseline request; Newman run 1 → 39 Pass / 15 Fail with a proposed verdict per failure; after my decision: BVA-06 oracle fixed and re-run; bug reports BUG-API1-01…03 (`apis/API1-GET-products/bugs.md`) and GitHub issues [kqanGit/eshop-sut#178](https://github.com/kqanGit/eshop-sut/issues/178), [#179](https://github.com/kqanGit/eshop-sut/issues/179), [#180](https://github.com/kqanGit/eshop-sut/issues/180) | | | *Verdicts proposed by the AI and accepted by me: 8 failures = 3 bugs; 6 = spec ambiguity (assumptions A4, A10, A11b); BVA-06 = test wrong (server closes the connection) → oracle changed. Final run 2: 40 Pass / 14 Fail* |

## 4. Summary of AI Accuracy
| Total audited | VALID | INVALID | INCOMPLETE | Rows without verdict |
|---|---|---|---|---|
| | | | | |

## 5. Conclusion (80–150 words)
<!-- Tự viết bằng lời của bạn -->

## 6. Mandatory Disclosure
> "[Test cases / script / dataset / report] was initially generated by [AI tool name]; I reviewed and modified [section X], added [edge cases Y, Z]; [section W] was written entirely by me. The detailed AI Audit Report is attached as Appendix A. I confirm I did not use AI to generate any artifact listed in the prohibited category."

## 7. Signature
Course: CS423 / CSC13003 – Software Testing · Instructor: · Date: · Signature:

## 8. Appendix – Verbatim AI outputs
### A1
<!-- Dán nguyên văn output hoặc ảnh chụp có nhãn -->
