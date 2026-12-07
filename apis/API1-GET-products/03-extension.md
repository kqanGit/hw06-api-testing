# API1 – `GET /api/products` · Human extension (≥ 5 cases AI missed)

| TC | What it tests | Why the AI missed it — tester | AI draft analysis (reference) |
|---|---|---|---|
| EXT-01 (G1) | `?search=Apple` → `[]`: a word found only in a description must not match (search is "theo tên") | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Model limitation** — the generator partitioned the *value* of `search` but never asked *which field* it is matched against. **Missing SUT context** — descriptions were not in the prompt, so no keyword could be chosen from them |
| EXT-02 (G2) | `?search=Phụ kiện` → `[]`: a category name is not a product name | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Missing SUT context** — the category list was never given to the generator. Note: `Laptop` was rejected as test data because it also appears in a description (would overlap EXT-01) |
| EXT-03 (G3) | `?search=MacBook+Pro` → exactly [MacBook Pro M3]: `+` decoded as a space (new Assumption A13) | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Prompt quality** — the prompt asked for "encoding" classes and the model only produced percent-encoded characters (`%2B` = literal plus), not the form-encoding meaning of `+` |
| EXT-04 (G4) | `?search=%E0%A4%A` → `400`, never `5xx` | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Model limitation** — every class assumed the query string can be decoded; invalid encoding sits *before* the domain of `search` |
| EXT-05 (G5) | `?search=%00` → `200 []`, never `5xx`, no DB error | Tôi nghĩ là AI có thể miss vì trong spec không có đề cập hoặc mô tả rõ ràng về trường hợp đó | **Prompt quality** — the security prompt listed SQL examples, so the risk classes stopped at SQL/LIKE characters |

*Column "Why the AI missed it — tester" written by the tester (07/12/2026). The last column is the AI's draft analysis, kept for reference. Category in the HW06 terms: characteristic of the API / spec (the spec does not mention or clearly describe the case).*

New assumption: **A13** — `+` in the query string means a space (application/x-www-form-urlencoded; WHATWG URL standard).

## Gap list (AI, Step 8 — produced on the tester's request "Có, liệt kê đi")
Classes / states / threats from Steps 1–5 (or from the SRS) that no case in the audited set (49 executable) covers. The tester chooses which gaps to turn into `EXT` cases and writes them.

| # | Gap | Source it comes from | Why the generated set missed it (draft) |
|---|---|---|---|
| G1 | Keyword that appears **only in a product description** (not in any name) → must not match | Q2/Q7 "tìm theo **tên**" | Model limitation: partitioned the *value* of `search`, not *which field* it is matched against |
| G2 | Keyword equal to a **category name** (`Laptop`, `Phụ kiện`) that no product name contains → must not match | Q2 "theo tên", Q3 `category_id` | Same as G1; missing SUT context (categories never shown to the generator) |
| G3 | **`+` as a space** (`?search=MacBook+Pro`) — form-style encoding | Step 2 encoding guideline | Encoding classes only covered percent-encoded characters (`%2B` = literal plus) |
| G4 | **Malformed percent-encoding** (`?search=%E0%A4%A`, `?search=%`) → `400`, never `5xx` | A10 (malformed input → 400), O5 | Classes assumed the query string can always be decoded |
| G5 | **Null byte / control character** (`%00`, `%0A`) in `search` | O5, SEC-05 (risk) | Risk list stopped at SQL/LIKE characters |
| G6 | **Emoji / 4-byte UTF-8** keyword (`📱`) → `200 []` | SCH-06 (UTF-8), risk | UTF-8 only tested with Vietnamese (2–3-byte characters) |
| G7 | **Valid `search` + unknown parameter** (`?search=MacBook&foo=bar`) → A11b says `400` | A11b × P2 | Model limitation: each invalid class tested alone, never against a valid one (interaction) |
| G8 | **Empty catalogue** (state S1 = 0 products, e.g. admin deletes all) → `GET /api/products` returns `[]` | S1 boundary (0 items) | State model only covered seed / seed + 1, not the lower boundary of the catalogue size |
| G9 | Other **wildcard syntaxes** (`*`, `?`, `.*`, `[a-z]`) matched literally | A6 (risk) | Only SQL `LIKE` wildcards were considered |
| G10 | **`Accept: text/html`** request header → response still JSON (or `406`), never HTML | O2, A1 | Headers were analysed only for `Authorization` |

Note for the report: this gap list was produced by the AI at Step 8. Writing at least one EXT case from your own idea (not from this list) makes the "AI missed" argument stronger.
