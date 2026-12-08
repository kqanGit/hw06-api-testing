# Pseudocode – AI-driven API Test Generator

> Follows the student's own diagram `diagram.png` (self-drawn). Draft wording with AI help, aligned to the diagram afterwards (see `ai/audit-report.md`).

Diagram → pseudocode mapping:

| Diagram element | Pseudocode |
|---|---|
| `API SPEC, README.MD` | `INPUT` (`api_spec`, `srs`) |
| 5 boxes fed by the spec: Input/Output/State · Lớp tương đương · BVA · transitional state · security checklist | the 5 `ANALYSE_*` steps |
| Vertical bar + "Human decide in each process" | `HUMAN_DECIDE(...)` after every step: nothing passes the bar without the tester's decision |
| `TestCase` | `BUILD_TEST_CASES` |
| Curved arrow from `TestCase` back to the analysis boxes | `repeat … until` loop: gaps / wrong cases found in the test cases send the work back to the analysis |

```text
INPUT : api_spec (api_specification.md), srs (README.md: FR-xx, SEC-xx), endpoint E
OUTPUT: test cases for E (test-cases.csv)

function GENERATE_TESTS(api_spec, srs, E):
    spec  ← EXTRACT_SECTION(api_spec, E)                  # method, path, params, body example
    rules ← FIND_RULES(srs, E)                            # FR / SEC lines about E or its feature

    repeat
        # --- 5 analysis processes, each fed by the spec (left side of the diagram) ---
        io    ← HUMAN_DECIDE("Input/Output/State",
                    ANALYSE_IO(spec, rules))              # path/query/header/body inputs, state vars, outputs + side effects
        parts ← HUMAN_DECIDE("Equivalence classes",
                    ANALYSE_PARTITIONS(io, rules))        # valid / invalid classes per input, minimum set
        bva   ← HUMAN_DECIDE("BVA",
                    ANALYSE_BOUNDARIES(parts, rules))     # b-u, b, b+u for ordered domains + extremes
        st    ← HUMAN_DECIDE("Transitional state",
                    ANALYSE_STATES(io, rules))            # valid / invalid transitions, repeat event, stale token;
                                                          # "N/A – read-only" + consistency checks if E changes nothing
        sec   ← HUMAN_DECIDE("Security checklist",
                    ANALYSE_SECURITY(io, rules))          # auth modes, role escalation, IDOR, SQLi, mass assignment, tampering, exposure

        # --- crossing the bar: human decides, then test cases are produced ---
        cases ← BUILD_TEST_CASES(parts, bva, st, sec)
        for c in cases:
            c.id, c.title ← NAME(c)                       # TC-API<n>-<CAT>-<nn>, Action + Function + Condition
            c.expected    ← FROM_SPEC(c, rules) or MARK_ASSUMPTION(c)
        cases ← HUMAN_DECIDE("TestCase", cases)           # audit: VALID / INVALID / INCOMPLETE

        gaps  ← FIND_GAPS(cases, io, parts, bva, st, sec) # what the test cases still miss or get wrong
    until gaps = ∅                                        # curved arrow: back to the analysis boxes

    return cases

function HUMAN_DECIDE(step, draft):
    SHOW(draft); WAIT for the tester
    return draft as approved / corrected by the tester    # the AI only proposes
```
