---
name: "consensus-revisions"
description: "Weekly consensus-revisions scan for Bobby Ashkenazi (SRS). Reads the refreshed Master comps workbook (formerly Potential Universe May '26 Master 400 companies; values CSV of Template (2), OneDrive), joins every Companies DB name (all tiers), and ranks 4-week Bloomberg BEST revisions to revenue, EPS and EBIT (next quarter, CY26, CY27) against price performance and valuation. Publishes a Notion page under Anthropic Output with Callouts (top 10 up/down, revenue 5%+ or EPS/EBIT 10%+ breaches, inflections, estimate-vs-price disconnects), sector summary and full table. Use whenever Bobby says \"run consensus revisions\", \"revisions scan\", \"estimate revisions\", \"who got revised up/down\", \"4-week revisions\", \"revisions vs performance\", or asks which covered names had the biggest estimate changes. Not for one company's print or guidance history (print-tables, earnings-preview) or peer KPI comps (operating-comps)."
---

# Consensus Revisions (weekly)

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


Answers one question each week: across Bobby's coverage, where did Street numbers move over the last four weeks, and does the stock and the multiple agree?

**Source of truth is Bloomberg BEST consensus from Bobby's workbook, not Visible Alpha.** Visible Alpha has no point-in-time history Claude can reach, so the 4-week change comes from Bloomberg's `BEST_*_4WK_PCT_CHG` fields. These come from the same refresh as the price performance and multiples, so all three are as of the same moment. Label the page accordingly and never call these numbers "VA".

## Token tally

Keep a running estimate from the moment this skill loads. Count tool results and file reads as characters ÷ 4 for prose, or ÷ 3 for tables, JSON and number-dense output; count your own output the same way. Report it as `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)` in the page footer and as the last line of the chat reply.

## Fixed locations

| What | Where |
|---|---|
| Companies DB | Notion data source `collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87` (Company, Ticker, Sector, Tier) |
| Workbook export (preferred input) | OneDrive `Documents/Trading comps/Master comps YYYY-MM-DD.csv` (values export of sheet `Template (2)`) |
| Workbook (live) | OneDrive `Master comps.xlsx`. Renamed Oct 2026 from `Potential Universe May '26 Master 400 companies.xlsx`; older exports keep the old name |
| Ticker map | Notion page `Consensus Revisions — Ticker Map` under Anthropic Output |
| Output parent | Anthropic Output `33ba883333de80a6ab40d2ed18985f31` |
| Scripts | `scripts/parse_workbook.py`, `scripts/build_revisions.py` (in this skill folder) |

## Why the CSV, not the .xlsx

The Microsoft 365 connector returns each .xlsx sheet with its full formula listing. On `Template (2)` that listing uses up the response after about 45 of ~470 rows, and there is no way to page within a sheet. A values CSV of the same sheet pages cleanly (`startPage=2`, ...) and has no formulas. The .xlsx is a last resort, and `parse_workbook.py` warns when it got fewer than 100 rows.

## Workflow

### Step 1 — Find this week's export and check freshness

`sharepoint_search(query="Master comps", fileType="csv", limit=20)`, and also `query="Potential Universe May '26 Master 400 companies"` for exports saved before the rename. Take the most recently modified CSV across both searches whose name starts with either title. Recently saved files can take a while to appear in the search index; if Bobby says he just exported and nothing new shows, look in `Documents/Trading comps` with `sharepoint_folder_search(name="Trading comps")` and `read_resource` on the folder URI before concluding it's missing.

- **Newest CSV older than 3 days** (by `lastModifiedDateTime` or the date in its name): stop. Tell Bobby the newest export's date and ask him to refresh the workbook on a Bloomberg machine and save a values CSV of `Template (2)` to `Trading comps` as `Master comps YYYY-MM-DD.csv`. That is the one action this skill needs from him each week.
- **No CSV at all:** fall back to the live .xlsx (sheet `Template (2)`). Say on the page that coverage is partial.

Record the file name and modified time; they go in the header callout.

### Step 2 — Read every page and parse

Call `read_resource(uri)`. Then call it again with `startPage=2`, `startPage=3`, and so on until the footer says `last page`. Large results are saved automatically under `/mnt/user-data/tool_results/`; use those paths. If a page comes back inline, write it to `/home/claude/run/wb_pN.txt` with `create_file` exactly as returned.

```
python scripts/parse_workbook.py <page1> <page2> ... --out /home/claude/run/wb.json
```

**Health gate.** The script prints any column with more than 25% error values (`#NAME?`, `#N/A`, ...).
- If performance or any `*_4WK_PCT_CHG` column is in that list, stop and report it. This means the workbook was saved without the Bloomberg add-in loaded. Don't publish.
- Otherwise continue, and list any individual errors in the "Not covered" toggle.

### Step 3 — Pull the Companies DB

The Notion connector exposes only `notion-query-multiple-data-sources`, which needs two sources. Pass the Companies collection plus its Call Notes relation `collection://350a8833-33de-8078-a0fe-000b4ca83e10`, and query only Companies:

```sql
SELECT "Ticker" ticker, "Company" company, "Sector" sector, "Tier" tier
FROM "collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87" ORDER BY "Row #" LIMIT 100 OFFSET <0,100,200,...>
```

Results cap at 100 rows. Page with `OFFSET` until `has_more` is false. Drop rows with no ticker and no company, and write the rest to `/home/claude/run/companies.json`. Every tier is in scope.

### Step 4 — Ticker map

Companies DB tickers are a mix of clean symbols (`NVDA`, `4062 JT`), names (`Kioxia`, `Lenovo`), typos (`Furujawa`) and private companies (SpaceX, Huawei, CXMT, OpenAI). The workbook uses Bloomberg tickers (`NVDA US Equity`, `285A JT Equity`). Fetch the `Consensus Revisions — Ticker Map` page. Its body is one JSON code block mapping a DB ticker to either a Bloomberg ticker or `"SKIP"`. Save that block to `/home/claude/run/ticker_map.json`; if the page doesn't exist yet, use `{}`.

The build script applies the map first, then auto-matches:
- exact ticker
- US-listed base ticker
- a listing code in the company name, e.g. "Accton (2345 TT)"
- a unique first-word match against the Bloomberg short name, marked `name-guess`

**The one stop.** If the build reports `name_guesses_to_confirm`, or public companies left unmatched, show them to Bobby in one short list (DB name → proposed Bloomberg ticker, or "not in workbook") and wait for his answer. Write the confirmed and SKIP entries back to the map page so future runs don't ask again. Private companies go in as SKIP without asking. If nothing needs confirming, don't stop.

### Step 5 — Build

```
python scripts/build_revisions.py --wb /home/claude/run/wb.json --companies /home/claude/run/companies.json \
  --map /home/claude/run/ticker_map.json --source-note "<csv file name>, saved <date time>" \
  --out-md /home/claude/run/page.md --out-json /home/claude/run/result.json
```

What the script does, so you can explain it without re-deriving it:
- **Periods.** Next quarter (`1FQ` override, labeled NQ), CY26 (`26BC`) and CY27 (`27BC`). Calendarized years keep peers comparable across fiscal calendars. If a period or metric is missing from the workbook, it is shown as a data-gap callout rather than silently dropped.
- **EBIT.** The script uses `BEST_EBIT_4WK_PCT_CHG` when the workbook has it. Otherwise it falls back to EBITDA and labels it "EBITDA proxy".
- **Top 10.** For each metric, the 10 largest up and 10 largest down revisions in the ranking period (default CY27; pass `--rank-period NQ` or `CY26` if Bobby asks). Each line shows all periods and the 30-day stock move.
- **Threshold breaches.** Every name with a revenue revision of ±5% or more, or an EPS/EBIT revision of ±10% or more, in any period. Split into raised and cut, sorted by size.
- **Inflections.** Revenue and EPS revisions point in opposite directions (revenue at least ±1% and EPS at least ∓2%).
- **Disconnects.** EPS revision of +5% or more while the stock fell 5% or more over 30 days, and the reverse.
- **Small-base guard.** A revision above ±100% means a near-zero base. It is shown with † and excluded from the rankings and medians.
- **Sector summary.** Median revision by sector (from the Companies DB Sector field) plus the median 30-day move.
- **Full table.** One toggle per sector with all revision cells, 7D/30D/90D/YTD performance, % of 52-week high, CY27 P/E and CY27 EV/Sales.

### Step 6 — Publish

`notion-create-pages` under parent `33ba883333de80a6ab40d2ed18985f31`:
- Title: `Consensus Revisions — YYYY-MM-DD`.
- Content: `page.md`, with a short **Read** paragraph prepended (3–5 sentences, your own synthesis of the callouts, e.g. which sectors are being revised up broadly versus idiosyncratic single-name moves, and where price hasn't followed), and the token-tally footer appended.

Don't add numbers to the Read paragraph that aren't on the page.

### Step 7 — Chat reply

Give a link to the page, 3–5 bullets (the biggest move up, the biggest move down, the sector with the broadest revisions, the most notable disconnect, and any data gaps), then the tally line. No tables in chat.

## One-time workbook setup (tell Bobby if the data-gap callout fires)

The workbook's revision block currently covers Sales, EPS and EBITDA for 26BC and 27BC. To get next quarter and true EBIT, add these column pairs beside the existing block, using the same `=@BDP($B…, field, "BEST_FPERIOD_OVERRIDE", period)` pattern:
- `BEST_SALES_4WK_PCT_CHG` and `BEST_EPS_4WK_PCT_CHG` with period `1FQ`
- `BEST_EBIT_4WK_PCT_CHG` with periods `1FQ`, `26BC` and `27BC`. Confirm the field in FLDS. If it doesn't exist, pull `BEST_EBIT` now and with a 4-weeks-ago `BEST_DATA_SOURCE_OVERRIDE`/date override, and add a ratio column.

The parser finds columns by header (field and period rows), so new columns are picked up with no code change.

## Rules

- Report numbers exactly as the workbook has them. Revisions and performance are percent points (1.8 = +1.8%).
- Never fill a missing cell from memory, from Visible Alpha, or from another source. A gap shows as "–".
- A `0.00` revision usually means no estimate change, or a field Bloomberg left at Fill=0. Treat it as no signal; the script already keeps zeros out of the top-10 lists.
- Duplicate rows in the workbook (the same ticker under several subsectors) are de-duplicated on the Bloomberg ticker.
- If Bobby asks for one sector or tier, filter `companies.json` before building, and say so in the header.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
