# AI Critique – HW06 API Testing (200–300 words)

> Main point by the student: "AI có thể bao quát được khá nhiều test case và design test rất hiệu quả nếu như có một api spec, và fr chi tiết". Wording expanded with Claude from that point and the audit data (`ai/audit-report.md`, row A46); reviewed by the student.

AI can cover a large number of test cases and design tests very efficiently when it is given an API specification and detailed functional requirements. In this homework Claude produced 163 test cases for three APIs; 127 (78%) were VALID as written, and its partitions, boundaries and security checklist found real defects such as the SQL injection in `GET /api/products` (#178) and the missing role check on `DELETE /api/admin/users/:id` (#191).

**Where it was wrong or incomplete.** The quality followed the quality of the input. Where the spec was silent, the AI had to guess: 11 cases were INVALID (mostly duplicates across steps, and DP-02, which needs a second admin that no API can create) and 25 were INCOMPLETE (vague data, non-repeatable oracles, several requests in one data row). Its own Postman scripts also failed at run time (null cart entries in API2, run order and numeric casting in API3).

**Why it missed them.** `api_specification.md` defines almost no responses, so every expected status was an assumption. The AI also reasons per parameter and per endpoint; cross-request and cross-API behaviour (merge logic, stale tokens, the RAM cart after a deletion) was not in the prompt, so most of my 15 extension cases came from there.

**What I learned.** A detailed spec is the AI's real input: the more precise the FRs, the better the tests. Where the spec is thin, the tester must state assumptions, review every step at a checkpoint, and execute the tests, because only execution exposes what the AI got wrong.
