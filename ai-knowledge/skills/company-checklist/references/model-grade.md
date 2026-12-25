# Grading an analyst's SRS model (item q1)

Bobby wants one grade on the page (A to F) with 1-2 bullets: where the model is and the two or three
things that set the grade. The full list of what to look for lives here, not on the page.

## Find the model
1. Analyst responsible: `stock_owner/KEY.analyst` (Bobby types it on the Stocks page). If blank,
   say which analyst folder held the model and leave the name for Bobby.
2. Microsoft 365 `sharepoint_search` "TICKER model", fileType xlsx. Models live in
   `Research/<Analyst>/Companies/<TICKER>/Models/SRS Models`; take the newest version (v28 over v27).
   `qr_model/KEY.source` also names the analyst, file and folder when a quarterly review was built.
3. Read it with `read_resource` (save to file; it lists the sheets first). Grade from the sheets you
   actually read and say so when only one tab was read.

## What to look for
The standard is the SRS **Financial Model Checklist**: OpenClaw Agent Feedback page
(`576c595f491082d689e581151461103e`), toggle **Analyst Checker Feedback**, Part II, sections 1-12.
Read it live each run (save the page and grep for "Part II: Financial Model Checklist"); if it has
changed, it wins over the summary below. Score each area 0 (missing), 1 (partial) or 2 (good):

| # | Area (Part II section) | 2 = good |
|---|---|---|
| 1 | Overall model quality | easy to navigate, SRS template, auditable, no broken links or unexplained hardcodes |
| 2 | Formatting | red historicals, blue assumptions, units and periods labelled, sources documented |
| 3 | Revenue build | dedicated revenue page, 1-3 defensible drivers per important business, evidence behind them |
| 4 | Guidance tracking | quarterly and annual guides by date vs consensus and actuals; analyst-day targets over time |
| 5 | Quarterly review page | segments, growth, margins, KPIs, guidance, vs guide / consensus / SRS, key commentary |
| 6 | Management commentary tracker | dated commentary on the key variables, direction of change, assumption affected |
| 7 | One-time items | reported vs normalized growth, pull-forwards, deferrals, restructuring adjusted |
| 8 | FX and organic | organic, FX, M&A, price, volume, mix separated where relevant |
| 9 | Consensus comparison | SRS vs current and prior consensus vs guidance vs actuals, drivers of the gap explicit |
| 10 | Growth and seasonality | historical seasonality, q/q, y/y, two-year stack, deviations explained |
| 11 | Incremental margins | incremental GM and EBIT margin, with why they change |
| 12 | Assumption discipline | each driver justified, no false precision, consistent across sheets |
| 13 | Current | updated for the latest reported quarter, consensus refreshed |
| 14 | Scenarios and valuation | upside, base and downside filled; live price and multiples on our numbers |

Total out of 28: **A 24-28 · B 18-23 · C 12-17 · D 6-11 · F 0-5** (or no model found). Use + / −
within a band. When only some sheets were read, grade what you saw and say "(N sheets read)".

## Bullet format
- `<b>FILE.xlsx</b> in <Analyst>/Companies/<TICKER>/Models, saved <b>YYYY-MM-DD</b>.`
- `<b>Grade X</b>: two strengths; one or two gaps (the gaps are what moves the grade).`
