---
name: comps-screen
description: "Idea screen over Bobby Ashkenazi's (SRS) Master comps trading-comps CSV. Reads the newest values export in OneDrive Trading comps, applies the $75mm liquidity gate and runs nine screens: 7D and 30D movers, estimates-up/stock-down and estimates-down/stock-up divergences (1-week revisions vs 7D, 4-week vs 30D, with implied re-rating), PEG cheap/expensive (CY27 and CY28 P/E ÷ revenue growth, file-wide and vs subsector, cyclicals flagged), revision inflections, 52-week position vs revisions, peer divergence, and near- vs out-year revisions. Scores confluence into long and short candidates and publishes a Notion page under Anthropic Output. Use when Bobby says \"run comps screen\", \"screen the comps\", \"comps ideas\", \"ideas from the trading comps\", \"PEG screen\", \"who's cheap on PEG\", \"estimates up stock down\", \"biggest movers in the comps\", or asks for ideas from the Master comps file. Not for the weekly revisions report (consensus-revisions) or source-based idea generation (idea-generator)."
---

# Comps Screen

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


Turns the Master comps file into a short list of names worth a look, and says why. One question per run: where do price, estimates and valuation disagree right now?

Numbers are Bloomberg BEST consensus from Bobby's workbook. Never call them Visible Alpha, and never fill a gap from memory or another source.

## Token tally

Keep a running estimate from the moment this skill loads. Count tool results and file reads as characters ÷ 4 for prose, or ÷ 3 for tables, JSON and number-dense output; count your own output the same way. Report it as `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)` in the page footer and as the last line of the chat reply.

## Fixed references

| What | Where |
|---|---|
| Input | OneDrive `Documents/Trading comps/Master Comps MM.DD.YY csv.csv` (values export of sheet `Template (2)`). Older exports may be named `Master comps YYYY-MM-DD.csv` |
| Feedback page | OpenClaw Agent Feedback `33aa883333de817c853ef25feefea41d`: toggles "Global Feedback to be read by every agent" and "Comps Screen Feedback" |
| Output parent | Anthropic Output `33ba883333de80a6ab40d2ed18985f31` |
| Scripts | `scripts/parse_comps.py`, `scripts/screen_comps.py` (this folder) |
| Tools (load in one `tool_search`) | `mcp__Microsoft_365__sharepoint_search`, `sharepoint_folder_search`, `read_resource`; `mcp__Notion__notion-fetch`, `notion-create-pages` |

Universe is every name in the file (Bobby's decision; it is broader than the Companies DB). The Datapoint Filter and Supabase do not apply: these are screen results, not sourced datapoints.

## Precedence

Bobby in the current conversation, then dated rules in the "Comps Screen Feedback" toggle, then this file. Global Feedback controls formatting and readability. If the toggle doesn't exist yet, say so in Inputs and continue.

## Workflow (one turn, end to end)

### 1. Feedback and file

Fetch the feedback page once. Then `sharepoint_search(query="Master comps", fileType="csv", limit=20)`. Take the newest CSV whose name starts with "Master comps" (case-insensitive). Also take the next-newest export at least 5 days older, if one exists, as the prior file for week-over-week inflections. The search index can lag a recent move or save; if Bobby says he just saved one and it isn't there, use `sharepoint_folder_search(name="Trading comps")` and read the folder.

If the newest export is more than 3 days old, stop and ask Bobby to refresh and re-export. That is the only stop.

### 2. Read and parse

`read_resource(uri)`, then `startPage=2`, `3`, ... until the footer says `last page` (usually 2 pages). Large results are saved under `/mnt/user-data/tool_results/`; pass those paths. If a page comes back inline, save it with `create_file` to `/home/claude/run/wb_pN.txt` exactly as returned. Do the same for the prior file if there is one.

```
python scripts/parse_comps.py <page files...> --out /home/claude/run/wb.json
python scripts/parse_comps.py <prior page files...> --out /home/claude/run/wb_prior.json   # optional
```

Health gate:
- `MISSING key columns` or any key column (7D, 30D, P/E, revisions) with more than 25% errors: stop and report. The export was saved without the Bloomberg add-in loaded.
- ADV over 25% errors: continue. The screen falls back to market cap (below) and lists those names in Inputs.
- More than 20% of rows still showing `#N/A Requesting Data`: continue, but put a warning at the top of the page and in chat. The export was saved before Bloomberg finished; ask Bobby to wait for the refresh to complete before saving next time.

### 3. Screen

```
python scripts/screen_comps.py --wb /home/claude/run/wb.json [--prior /home/claude/run/wb_prior.json] \
  --source-note "<file name>, saved <date time ET>" --out-md /home/claude/run/page.md --out-json /home/claude/run/result.json
```

Add `--group "DRAM,NAND"` if Bobby asks for specific subsectors, and say so in the page header.

What the script does, so you can explain it without re-deriving it:

- **Liquidity.** 3-month average daily value traded of at least $75mm. Where ADV is an error cell, a name passes on market cap of $5bn or more (tagged ‡ADV n/a). If cap is also missing it is kept and tagged ‡liquidity unverified. Excluded names are listed in Inputs.
- **Groups.** Bobby's subsector buckets from the sheet's header rows. A name listed under several buckets shows all of them and is compared against the largest.
- **Movers.** Top and bottom 10 by 7D and 30D. Context only; not scored.
- **Estimate vs price.** 1-week EPS revision of ±1.5% or more against a 7D move of ∓5% or more, and 4-week EPS revision of ±4% or more against a 30D move of ∓5% or more. CY27 is used, falling back to CY26. Implied re-rating = price move − revision.
- **PEG.** P/E ÷ consensus revenue growth (in percent points), for CY27 and CY28. Not meaningful when P/E ≤ 0 or growth < 3%. Cheap means bottom decile of the file or at most half the group median. Expensive means top decile or at least double the group median. CY28 must not contradict CY27. Names in cyclical groups (DRAM, NAND, HDDs, WFE, wafers, MLCCs, substrates, packaging equipment, test, OSAT, miners) are tagged ⟳: PEG looks cheapest at peak earnings, so EV/Sales is shown alongside and they get half weight on the cheap side.
- **Inflections.** These come from the prior export when there is one: a CY27 4-week revision that flips sign week over week. Otherwise the script uses proxies: a 4-week cut with a 1-week raise (or the reverse), and a 3-month cut with a 4-week raise on CY26.
- **52-week position.** Within 5% of the 52-week high while CY27 EPS is cut 2% or more is short-leaning. More than 35% below the high while CY27 EPS is raised 3% or more is long-leaning.
- **Peer divergence.** 30D move at least 20 points away from the group median (groups of 4 or more), where the revision doesn't explain the gap.
- **Near vs out year.** CY26 cut 3% or more while CY27 is raised 3% or more means the Street is looking through. The reverse is a pull-forward.
- **Confluence.** Weights: 30D divergence 2, 7D divergence 1.5, inflection 1.5, PEG 1, 52-week 1, near/out 1, peer 0.5. A name becomes an idea at |score| ≥ 1.5 with at least two screens, or a 30D divergence on its own. Names with long and short hits go to "Conflicting signals".
- **Guards.** Revisions above ±100% (near-zero base) and exact 0.00 revisions are ignored.

All thresholds sit in `CONFIG` at the top of `screen_comps.py`. Dated rules in the feedback toggle may change them for a run; record any change in Inputs.

### 4. Write the Read and publish

Replace the `Read:` placeholder under Key Themes with 3–5 sentences of your own synthesis of the page. Cover which groups are being revised up while trading down (or the reverse), whether the long list is one theme or idiosyncratic, any cyclical concentration in the PEG-cheap list, and why the short list is thin or crowded. Use only numbers that are on the page.

`notion-create-pages` under parent `33ba883333de80a6ab40d2ed18985f31`. Title: `Comps Screen — YYYY-MM-DD`. Content: `page.md`, with the token-tally footer appended. If Notion rejects the `<details>` toggles, convert them to Notion toggle syntax and retry rather than dropping content.

### 5. Chat reply

Give the page link and 4–6 bullets: the top long and top short with their reasons, the strongest group-level divergence, the PEG standouts (with a cyclical caveat if relevant), and any data-health warning. End with the tally line. No tables in chat.

## Rules

- Report numbers exactly as the file has them. Revisions and performance are percent points.
- A gap shows as "–". Never estimate a missing multiple, growth rate or ADV.
- The screen surfaces candidates; it is not a recommendation. Lead with why each name hit, not with a verdict.
- If a confluence idea rests on an outlier cell (e.g. a 0.0 P/E, a growth rate above 200%), say so on the line rather than silently keeping it.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
