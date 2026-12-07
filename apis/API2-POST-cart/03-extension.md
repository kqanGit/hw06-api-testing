# API2 – `POST /api/cart` · Human extension (≥ 5 cases AI missed)

| TC | What it tests | Why the AI missed it — tester | AI draft analysis (reference) |
|---|---|---|---|
| EXT-01 (G3) | Cart {id 1 ×1} at catalogue price, add id 1 again with `price: 1` → the merged line keeps 30 000 000 | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Model limitation** — price tampering was tested only on a first add; the model reasons per request and never combined a threat with the merge transition |
| EXT-02 (G5) | Cart {id 1 ×1}, add `"id": "1"` → never a second line for product 1 | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Model limitation** — invalid-type classes were applied only to an empty cart; the effect of a wrong type on an *existing* line needs state + type together |
| EXT-03 (G6) | Cart {id 1 ×2}, add `"quantity": "3"` → `400` or the number 5, never `"23"` | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Prompt quality / model limitation** — the concatenation risk was seen (SCH-06) but tested with numbers only, which cannot concatenate |
| EXT-04 (G8) | Body with `quantity` twice (`1` then `-5`) → the line never decreases | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Model limitation** — the model treats a JSON body as a map, so a repeated key cannot be expressed; only raw text shows it |
| EXT-05 (G1) | `quantity: "abc"` → `400`, no `NaN` line | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Prompt quality** — one representative per "wrong type" class (`"2"`); a non-numeric string is a different risk (`NaN`) |

*Column "Why the AI missed it — tester" written by the tester (07/12/2026, same sentence as API1). The last column is the AI's draft analysis, kept for reference.*

## Gap list (AI, Step 8 — produced on the tester's request "Liệt kê gap list")
Classes / transitions / threats from Steps 1–5, the SRS, or the tester's own "What to cover" list (`HW06_Group_Task_Assignment.md`, written before generation and deliberately not given to the generator) that no case in the audited set (64 executable) covers. The tester chooses which gaps to turn into `EXT` cases.

| # | Gap | Source it comes from | Why the generated set missed it (draft) |
|---|---|---|---|
| G1 | **Non-numeric string quantity** `"abc"` (NaN risk) — the set only has the numeric string `"2"` | Tester's What-to-cover list · P35 | One representative per "wrong type" class; a numeric string may be coerced, a non-numeric one may become `NaN` — a different risk |
| G2 | **Non-numeric string price** `"free"` (NaN in totals) — the set only has `"100000"` | Tester's What-to-cover list · P29, FR-08 | Same as G1 |
| G3 | **Price tampering through the merge path**: cart has id 1 at catalogue price, add id 1 again with `price: 1` → the merged line must keep 30 000 000 | A3 × Q6 (merge) | Model limitation: tampering tested only on a first add; never combined with the merge transition (cross-request) |
| G4 | **Merge key = `id`, not `name`**: cart has id 1, add id 1 with another `name` → still one line | Q6, A8 | A8 was written but no case targets it; DP-18 uses an empty cart |
| G5 | **String id against an existing line**: cart has id 1, add `"id": "1"` → must not create a second line (`400`, or merged into the same line) | Q6 × P15 | Invalid-type classes were tested only on an empty cart, never against existing state |
| G6 | **String quantity in a merge**: cart has id 1 ×2, add `"quantity": "3"` → `400`, or quantity is the number 5; Fail if `"23"` | Q6 × P35 · SCH-06 | SCH-06 checks concatenation only with numeric inputs, which cannot concatenate |
| G7 | **Boolean quantity** `true` (JavaScript coerces `true` → 1) → `400` | A4 · P35 | Wrong-type classes listed string / decimal / null, not boolean |
| G8 | **Duplicate JSON key** `{"…","quantity":1,"quantity":-5}` (last value wins) → `400` or quantity 1; Fail if the line decreases | A4 × P33 · risk | Model limitation: bodies are reasoned about as maps, so duplicate keys are invisible |
| G9 | **Admin and user carts are separate**: admin adds id 3 → user's cart unchanged | A12 · DP-02 | ST-03 checks isolation only between two normal users |
| G10 | **`price` / `quantity` as array or object** (`"quantity":[2]`, `"price":{"v":1}`) → `400`, never `5xx` | A10 · risk | Wrong-type classes covered scalars only |

Note for the report: G1–G2 come from your own What-to-cover list; G3–G10 were found by the AI at Step 8. Writing at least one EXT case from your own idea (not from this list) makes the "AI missed" argument stronger.
