# Pseudocode – AI-driven API Test Generator

> Draft produced with AI help (see `ai/audit-report.md`, row A6). Review it and make it match **your own** diagram.

```text
INPUT : api_spec (api_specification.md), srs (README.md: FR-xx, SEC-xx), endpoint E
OUTPUT: test-cases.csv for E, postman data file + flow requests, audit rows

function GENERATE_TESTS(api_spec, srs, E):
    spec   ← EXTRACT_SECTION(api_spec, E)                 # method, path, params, body example
    rules  ← FIND_RULES(srs, E)                           # FR / SEC lines that mention E or its feature
    io     ← DESCRIBE_IO(spec, rules)                     # inputs (path/query/header/body), state vars, outputs
    io     ← HUMAN_CHECKPOINT("I/O table", io)

    parts  ← []
    for v in io.inputs:
        parts += PARTITION(v, rules)                      # range / set / must-be / wrong type / missing / extra
    parts  ← HUMAN_CHECKPOINT("partitions", parts)
    bva    ← for p in parts if ORDERED(p): {b-u, b, b+u} ∪ extremes
    bva    ← HUMAN_CHECKPOINT("boundaries", bva)

    if CHANGES_STATE(E, rules):
        sm     ← BUILD_STATE_TABLE(E, rules)              # valid + invalid transitions, idempotency, stale token
    else:
        sm     ← "N/A – read-only" + CONSISTENCY_CHECKS(E)
    sm     ← HUMAN_CHECKPOINT("state model", sm)

    sec    ← for check in SECURITY_CHECKLIST:             # auth modes, role escalation, IDOR, SQLi, mass assignment, tampering, exposure
                 if APPLICABLE(check, E): check
    schema ← DERIVE_JSON_SCHEMA(spec, rules)
    (sec, schema) ← HUMAN_CHECKPOINT("security & schema", sec, schema)

    cases  ← MINIMUM_SET(parts) ∪ bva ∪ sm ∪ sec ∪ SCHEMA_CASES(schema)
    for c in cases:
        c.id, c.title  ← NAME(c)                          # TC-API<n>-<CAT>-<nn>, Action + Function + Condition
        c.expected     ← FROM_SPEC(c, rules) or MARK_ASSUMPTION(c)
        c.postman      ← "DD" if SINGLE_REQUEST(c) else "Flow"
    WRITE_CSV(cases, source = "AI")
    LOG_AUDIT_ROW(prompt, output = cases)
    return cases

function AUDIT(cases):                                    # human
    for c in cases: c.label ∈ {VALID, INVALID, INCOMPLETE}; c.reason; c.correction

function EXTEND(cases, io, parts, sm, sec):               # human, ≥ 5
    gaps ← UNCOVERED(parts ∪ sm ∪ sec, cases)
    return human-written EXT cases + "why the AI missed it"

function EXECUTE(cases):
    RESTART_BACKEND()                                     # reseeds DB, clears in-memory cart
    EXPORT_DATA_FILE(cases where postman = "DD")
    EXPORT_FLOW_REQUESTS(cases where postman = "Flow")
    report ← NEWMAN_RUN(collection, env, data, header X-Student-Id)
    proposed ← COMPARE(report, cases)
    confirmed ← HUMAN_REVIEW(proposed)                    # bug / test wrong / ambiguity / re-run
    return confirmed

function REPORT(confirmed):
    bugs ← GROUP_BY_ROOT_CAUSE(confirmed where status = Fail)
    if HUMAN_SAYS_YES(): CREATE_GITHUB_ISSUES(bugs)
    BUILD_EXCEL(); COMPUTE_SUMMARY()
```
