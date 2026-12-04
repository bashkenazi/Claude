## Weighting (Bobby, 2026-12-03)

Admission decides Keep or Remove. Weight decides how much a kept row counts: its order on the page, whether it reaches Callouts, and which rows thesis owners grade first. Two things make a datapoint heavier: **the variable comes up a lot**, and **the variable moves the stock**. Weight never admits a row that failed admission, never raises `confidence` and never changes `field_impact`. Stock moves are still not datapoints (What fails); here they only measure how much the market cares about the variable.

**Name the variable first.** The specific model driver the row moves, in 2–5 words, narrower than `field_key`: "MU HBM pricing", "ANET AI back-end revenue", "TSMC CoWoS capacity", "MSFT Azure growth". Rows on the same company and variable share one weight.

**1. Recurrence: does it come up a lot?**

- **Run count:** independent sources in this run citing the variable. Relays of one origin count once (Relays are not corroboration).
- **Stored count:** rows in `research_evidence` for the company (all its `research_id`s) touching the variable in the last 90 days. Use the stored-evidence pull (Auto-load step A) plus one batched `ilike` on the variable's terms; no extra query per row.
- **Key debate:** the variable is a named debate for the company (Canary key debates, the meeting-prep key debates, or repeated analyst questions on the last earnings call, when the calling skill already has them loaded).

| Recurrence | Test (any one) |
| --- | --- |
| High | 3+ independent sources in the run; or 5+ stored rows in 90 days; or a named key debate. A widely repeated view is High by definition. |
| Medium | 2 independent sources; or 2–4 stored rows in 90 days |
| Low | First or only mention |

**2. Price sensitivity: does it move the stock?**

- **Move ratio:** the stock's excess return vs its benchmark over the event day and next trading day, divided by the stock's 60-day median absolute two-day excess return. Benchmark: SOX for semis, IGV for software, the sector ETF otherwise, the local index for non-US names.
- **Historical:** the median move ratio on prior event dates for the same variable (stored rows from step A, up to 180 days) and on the last 4 earnings dates where the company or the source named this variable as the driver of the reaction.
- **Current:** the move ratio on this row's `event_date`, counted only when this datapoint is the identifiable cause: no earnings print, guide, rating-driven note, macro shock or other company news that day, or the source itself attributes the move to it.

| Price sensitivity | Test |
| --- | --- |
| High | Historical median ≥ 2.0x, or an attributable current move ≥ 2.0x |
| Medium | 1.0–2.0x |
| Low | < 1.0x, or no consistent reaction |
| Unknown | Fewer than 3 prior observations and no attributable current move ("thin history"), or no price data. Treat as Medium for ordering and say so. |

Prices: one FactSet `FactSet_GlobalPrices` pull per ticker and benchmark per run (1 year daily), reused for every row; only for tickers with kept rows. If FactSet is unavailable, mark price sensitivity "not checked" and weight on recurrence alone.

**3. Combine.**

| Recurrence \ Price | High | Medium / Unknown | Low |
| --- | --- | --- | --- |
| **High** | **High** | **High** | **Medium**: "talked about, not traded on" |
| **Medium** | **High** | **Medium** | **Low** |
| **Low** | **High**: "stock-moving" | **Medium** | **Low** |

Materiality still scales within a weight: a 2% order on a High-weight variable does not outrank a 10% order on a Medium one; flag the call when unclear.

**4. Overrides: systemic company + top-tier source (Bobby, 2026-12-04).** Weight is **High** regardless of the matrix when both hold:

- **Systemic company:** a company whose demand or funding sets the outlook for much of Bobby's coverage: OpenAI, Anthropic, xAI, the hyperscalers (MSFT, AMZN, GOOGL, META, ORCL), NVDA, TSMC. A change in its revenue, compute plans or funding is a read-through to the whole AI supply chain.
- **Top-tier source:** a company disclosure, or a reporting outlet with an editorial standard and a track record on the company (WSJ, FT, Bloomberg, Reuters, The Information), carrying specific numbers. A tweet, aggregator or relay of the same story is not the source; trace it to the outlet.

Example: WSJ, 2026-12-03 — OpenAI ended Nov at ~$50B ARR, ~20% below its internal target, flat since Q3; ads ~$3B run-rate; >$130B cash at Q3-end (SB #70971). Bobby: "the strongest of data points."

Private companies have no stock to price-check: measure price sensitivity on the listed names the read-through runs to (for OpenAI: MSFT, ORCL, NVDA, AMD, CRWV, SoftBank) and name the basket on the page. The override sets weight only; `confidence` still follows the entry contract (Bobby may set it for a row).

**Where weight shows.**

- On the page beside each kept row: `Weight H · cited 4 · 2.3x` (recurrence count, historical move ratio; "n/c" when not checked). Callouts and in-section order sort by weight, then intensity (🟢🟢/🔴🔴), then date.
- Weight is not staged: the nine-field contract and the Supabase schema are unchanged. A `weight` column would need Bobby's explicit approval of a schema change.
- Low-weight rows still load if they pass admission and the load gate; weight orders, it does not filter.
- Thesis owners and the META manager grade High-weight rows first and may cite the move ratio as evidence of what the stock trades on.
- Record in the Inputs section: tickers price-checked, benchmark used, rows with thin history.

