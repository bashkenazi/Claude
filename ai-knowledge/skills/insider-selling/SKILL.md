---
name: insider-selling
description: Insider selling and buying analysis for Bobby Ashkenazi (SRS) on one company. Pulls Form 4 trades, 10b5-1 plans, vests and the latest proxy (InsiderScore / Verity, Canary) and shows, in an agreed layout - a collapsible summary of where each insider's selling trend changed; selling and buying by 1, 3, 6, 9 and 12 month windows; an insider table filterable by window with each person's proxy stake (vested incl. RSUs vesting within 60 days, unvested RSU, unvested PSU), shares sold and bought, shares vested in the window, % of vested stake and % of total stake sold, 10b5-1 share and a trend tag, with click-through to itemized trades and vests; pay and governance in tables (pay mix by component, how each piece is earned against Street numbers, governance); and everything Canary and InsiderScore flagged. Runs the pay-governance skill on the same proxy. Writes the Insider selling sub-tab on the Bobby Tech Daily Stocks tab, an Anthropic Output page and an Insider Selling toggle on the Thesis - Revised page. Use when Bobby says run insider selling, insider selling on a ticker, who is selling, how much have insiders sold, is management buying, how much stock does the CEO own, or asks about Form 4s, 10b5-1 plans or insider track records. Also called by the stock deep dive. Not for 13F fund positioning (thirteenf-tracker).
user-invocable: true
argument-hint: "[ticker] [optional: insiders to force in, 'skip pay', 'stage only']"
---

# Insider Selling

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill, inside the layout below. See "Output presentation (required)" at the end.

One run = one company. The questions: **has anyone's selling pattern changed; how much of their stake have insiders sold or bought, inside or outside 10b5-1 plans; how does that compare with what vested; and what have Canary and InsiderScore already flagged?** A steady monthly 10b5-1 seller is not news. A change in pace, size, price steps or plan size is.

Not a routine (on demand, or called by the deep dive). Runs end to end in one turn, no confirm step.

## Run cost tally

Running token tally from load: characters ÷ 4 for prose, ÷ 3 for tables / JSON / numbers; count every tool call; label "est.". Footer and last chat line: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`. QLYS test (2026-12-24): ~195k est. with pay-governance, ~45 tool calls. Keep it there: pull FactSet consensus history as one snapshot per period (not monthly frequency), read only the proxy sections listed below, and save large pulls to disk and query them rather than reading them whole.

## Fixed references

| What | Value |
|---|---|
| Universe | Companies DB `collection://dafc595f-4910-83ae-854b-87195fe454aa` (Company / Ticker / Sector / Tier). Retired IDs: SRS Workspace Link Sheet `421c595f491081bebdd1ff2f165817df`. |
| Feedback page | OpenClaw Agent Feedback `576c595f491082d689e581151461103e` (SRS-workspace copy of `33aa8833…`): "Global Feedback to be read by every agent" and "Insider Selling Feedback" (if present). |
| Anthropic Output parent | `2d0c595f4910838a82bf0110e2694937` |
| Thesis page | "[TICKER] Thesis - Revised" (or "(Clean)"); ignore URLs stored before 2026-11-23. |
| Bobby Tech Daily | `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`, collections `insider_selling` and `pay_governance`; `references/artifact-tab.md`. |
| Format reference | QLYS test page agreed 2026-12-24: `https://claude.ai/artifact/RXv1oYFo9qif9NPiappZRn` (repo copy `dashboards/insider-selling/qlys-test.html`). |
| Datapoint Filter | `datapoint-filter/SKILL.md` + `references/entry-contract.md`. |
| Supabase | project `hftouzahniiwigcchvje`, table `public.research_evidence`, `mcp__Supabase__execute_sql`; `loaded_by` = `insider-selling`. |
| Companion skill | `pay-governance` (same proxy, same run). |
| Script | `scripts/insider_metrics.py` (docstring = input schema). |

## Tools (one ToolSearch call)

`mcp__Insider_Score__get_research, mcp__Insider_Score__get_insider_transactions, mcp__Insider_Score__tenb5_plans, mcp__Insider_Score__pledged_shares, mcp__Insider_Score__get_10kq_cover_page_data, mcp__Insider_Score__get_latest_filing, mcp__Insider_Score__get_filing_content, mcp__Insider_Score__get_filing_list, mcp__Insider_Score__get_stock_grants, mcp__Insider_Score__get_company_events, mcp__Insider_Score__search_filings, mcp__Canary_Data__insider_trading, mcp__Canary_Data__insider_transactions, mcp__Canary_Data__insider_stock_prices, mcp__FactSet__FactSet_GlobalPrices, mcp__FactSet__FactSet_EstimatesConsensus, mcp__Notion__notion-fetch, mcp__Notion__notion-search, mcp__Notion__notion-create-pages, mcp__Notion__notion-update-page, mcp__Supabase__execute_sql`

## Precedence

1. Bobby in the conversation. 2. Named Overrides below. 3. The Datapoint Filter (Notion master, then installed copy) for staged rows. 4. Feedback toggles: retrieval, layout and formatting only; a rule dated after this file wins on those points; a toggle cannot change admission, the entry contract or the auto-load gate (report the conflict in Inputs).

**Named overrides**

- 2026-12-24 (Bobby): layout, section order and stake definitions below; trend change is the headline; top 10 insiders; windows 1/3/6/9/12M; buys split by 10b5-1 vs open market; no plan-shares-left column, no largest-holders section, no change-in-control section; pay and governance as tables; the run's material callouts auto-load to Supabase through the Datapoint Filter (upload authorization for this skill).

## Stake definitions (agreed 2026-12-24)

- **Vested stake** = the person's beneficial ownership in the latest proxy table, **including** RSUs vesting (and options exercisable) within 60 days. Insiders' vested stakes sum to the proxy's group line; check it.
- **Unvested RSU** = RSUs vesting after those 60 days, on the proxy record-date basis: the Outstanding Equity Awards table (fiscal year-end) less vests between year-end and the record date, less the 60-day RSUs. Directors: the director-compensation footnote.
- **Unvested PSU** = unvested PSUs at target, including over-performance shares held back to a later tranche.
- **Total stake** = vested + unvested RSU + unvested PSU.
- **% of vested stake sold (bought)** = shares sold (bought) in the window ÷ vested stake. **% of total stake sold** = shares sold ÷ total stake.
- **Vested in window** = gross RSU vests and PSU certifications in the window, from the vesting schedules and Form 4 award rows. Above 100% of vested stake means the person sells as shares vest. Show it; this column explains it.
- Denominators stay fixed at the proxy date. Grants after the proxy are not added; list them in the notes. Windows can start before the proxy date; say so.
- **Check whether the company's Form 4 holdings include unvested RSUs** (QLYS's do: an award row's "owned after" jumps by the grant). If so, never use Form 4 "% of holdings" as a stake measure.

## Step 0: Feedback and company

Fetch the Feedback page once (Global + Insider Selling toggles). Resolve the ticker in the Companies DB. Benchmark ETF for the rating: SOXX (US semis and hardware), SPY (other US), EWY / EWT / EWJ / VGK for Korea / Taiwan / Japan / Europe. Non-USD listing: pass `fx_to_usd`. No Form 4 coverage (non-US): say so in one line and run what Canary has.

## Step 1: What Canary and InsiderScore flagged

`get_research` (`ticker_list=[T]`, 12M, `limit=20`; once each with `type` Selling, Buying and none) and `Canary_Data__insider_trading` (12M, all pages). Research notes go to `source_reports` (src, date, title, two-line summary, url); flags and Form 4 notable events go to `source_patterns` with `src` "Canary" or "InsiderScore". These fill section 5 and inform the summary.

## Step 2: Pull the data (in parallel)

| What | Tool | Call |
|---|---|---|
| Form 4 trades, 3 years | `get_insider_transactions` | `tickerlist=[T]`, `period=1095`, `aggregate_by="none"`, `txntypes` Buy, Sell, Exercise, Exercise Sell, Gift, Proposed Sale |
| 10b5-1 plans, 3 years | `tenb5_plans` | `tickerlist=[T]`, `days=1095` |
| Canary raw trades (**required**: on QLYS they caught 3,846 sh InsiderScore lacked) | `Canary_Data__insider_transactions` | both dates set, 12M, all pages |
| Grants and vest-type rows, 2 years | `get_stock_grants` | `tickerlist=[T]` |
| Daily prices, 3 years; benchmark | `Canary_Data__insider_stock_prices`; `FactSet_GlobalPrices` (`fields=["price"]`) | |
| Shares outstanding | `get_10kq_cover_page_data` | `ticker=T` |
| Departures | `get_company_events` | 12M |
| Pledges | `pledged_shares` | `tickerlist=[T]`, `pledge_status="all"` |
| Proxy | `get_latest_filing` (`DEF 14A`) → `get_filing_content` | output is saved to disk: list section titles, then print only the sections below |

Proxy sections to read: Security Ownership of Certain Beneficial Owners and Management (table + footnotes), Outstanding Equity Awards at FY-End, Director Compensation (footnotes), Stock Ownership Guidelines, plus what pay-governance needs (Summary Compensation Table, bonus plan, equity grants and PRSU sections, say-on-pay engagement, pay versus performance, board composition). Keep the extracted text on disk for pay-governance. Fallbacks: `get_filing_list` + EDGAR, then `srs-documents`, then IR site.

## Step 3: Reconcile

InsiderScore is the primary ledger; match Canary at the transaction level (insider, date, shares within 1%; names on sorted tokens). A Canary trade with no InsiderScore match is added as `canary_only` and listed in the notes. Trusts are attributed only when a footnote says so (`entity`). Gifts reduce holdings, not sales. Form 144s are intent, never sales. Departed insiders go in `departed`. Vests (RSU vests, PSU certifications) go in `vests`; derive quarterly RSU vests from the awards table (equal installments) and certifications from Form 4 award rows.

## Step 4: Compute

```bash
python3 scripts/insider_metrics.py input.json > metrics.json
```

Produces windows (sellers, shares and $, % of vested and total stake, % shares out, vested in window, % 10b5-1, buys and buys outside 10b5-1, pending 144s), per-insider stake, window metrics, trend tag and monthly series, itemized trades and vests (12M), merged patterns (source-labelled), plans and smart-seller ratings.

**Trend.** The script tags each insider accelerating / slowing / stopped / routine / none from last-3M versus prior-12M monthly averages. Check every tag against the monthly series and write a one-to-two-sentence `trend_note` per insider: what the steady pattern was, what changed (pace, block size, price steps, plan size versus the last plan, timing off the vest calendar), and whether it is routine. Lumpy vest-timed sellers are routine even when the ratio says otherwise. Plan completion is not cessation.

## Step 5: Pay and governance

Unless Bobby says "skip pay", run `pay-governance` on the saved proxy text, handing over price, market cap and shares outstanding.

## Step 6: Output (agreed layout, in this order)

1. **Verdict** (one line), then **Summary** as a collapsed toggle: trend changes first (who changed, how, the number), then routine and stopped sellers in one line, then sold vs vested (12M), then any InsiderScore or Canary read that matters.
2. **Selling and buying by window**: rows 1M, 3M, 6M, 9M, 12M; columns sellers, shares sold, $ sold, % of vested stake, % of total stake, % shares out, vested in window, % 10b5-1, buys $, buys outside 10b5-1.
3. **Insiders** (top 10, then "Other insiders (n)"), with a 1/3/6/9/12M filter: name and role, vested stake (proxy date), unvested RSU, unvested PSU, total stake, sold (sh, $), bought (sh), vested in window, % of vested stake, % of total stake, % 10b5-1, trend tag. Clicking a name shows the trend note, the monthly averages, the smart-seller rating (n) and every trade and vest in the window. Show the proxy filing and record dates in the header.
4. **Pay and governance** (from pay-governance): pay-mix table, how-each-piece-is-earned table, target vs actual vs Street table, governance table.
5. **What Canary and Verity (InsiderScore) flagged**: one table, newest first, source-labelled, research notes linked.
6. Data notes and Inputs: denominators and their dates, grants after the proxy, reconciliation gaps, sources, 📤 Supabase load block, footer.

**Where it goes:**

- **Bobby Tech Daily, Stocks tab** (the interactive version; the filter and click-through live here): `references/artifact-tab.md`. Write `insider_selling` (doc id = Stocks key) with the script's `artifact_doc` plus `verdict`, `read`, per-insider `trend_note`, `notion_url`, `generated`.
- **Notion, Anthropic Output**: "[TICKER] Insider Selling — YYYY-MM-DD", same sections; Notion cannot filter, so section 3 shows the 3M and 12M columns side by side and the itemized trades go in a toggle per insider. Link the Tech Daily tab at the top.
- **Notion, thesis page**: toggle **Insider Selling · updated YYYY-MM-DD** with the verdict, the summary and the window table, linking the Anthropic Output page. Replace an existing toggle; move one older than ~18 months to "Old".

Create the Anthropic Output page as soon as Step 4 is done (checkpoint), then fill it.

## Step 7: Stage and auto-load to Supabase

Read the Datapoint Filter and entry contract first; if missing, skip and say so. Candidates (0-3): a trend change by the CEO, CFO or a 10% owner; open-market buys; a new plan that is large against the last one; an early plan termination. Routine scheduled selling fails admission. `field_key` `shareholder_return` or `risk`; `source_type` `company` (`primary_source` "Form 4 filed YYYY-MM-DD" or "DEF 14A filed YYYY-MM-DD"); `event_date` = filing date; `loaded_by` = `insider-selling`. Follow the filter's stored-evidence check, load gate, insert and read-back. "stage only" turns loading off. Mark `SB #id` or `Held: reason` on the page.

## Step 8: Reply in chat

Short: ran cleanly or what failed, the verdict, the trend changes, links, `Supabase: N loaded (IDs a–b) · H held · D duplicates skipped · F failed`, footer.

## Failure handling

A source fails: retry once, continue, say which section is thinner. Proxy unreadable: stake columns blank, pay-governance skipped, say so. Awards table missing for a holder: unvested "n/d", not zero. Never invent holdings or vests; estimated vest dates are labelled "est.".

## Output presentation (required)

Load the `presentation` skill and apply its output contract and final check inside this layout: verdict first, five-step rating dots on section headers and rows, ⚡ on trend changes, bolded skim path with YYYY-MM-DD dates, detail behind toggles or click-through. This skill's layout wins on any conflict.
