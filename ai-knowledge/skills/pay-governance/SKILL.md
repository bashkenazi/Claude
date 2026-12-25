---
name: pay-governance
description: Pay and governance read of one company's latest proxy (DEF 14A) for Bobby Ashkenazi (SRS). Compares every annual-bonus and PSU target (threshold / target / max) with Street consensus when it was set and now, last year's actual and guidance, and flags targets the Street has already beaten (e.g. QLYS growth targets set below consensus) with the implied payout; plus pay mix by component (% from salary, cash bonus, time RSUs, PRSUs) and change vs TSR, how each piece is earned, say-on-pay support and trend, and board changes, structure and other proxy flags, all as tables. Shown inside the insider-selling output (Tech Daily Insider selling tab, Anthropic Output page) and as a Pay & Governance toggle on the Thesis - Revised page. Use when Bobby says pay and governance, comp review, how is management paid, are the bonus targets easy, say-on-pay, board changes, or read the proxy. Run automatically by insider-selling on the same proxy. Not for insider trades (insider-selling).
user-invocable: true
argument-hint: "[ticker] [optional: proxy year, 'stage only']"
---

# Pay and Governance

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

One run = one company. The questions: **how is management paid (what share comes from each component), is that pay earned against a bar the Street had already set higher, did shareholders push back, and is the board changing?** `insider-selling` looks only at trades; this skill reads what the proxy says about incentives and control.

Not a routine: run on demand or by insider-selling / the stock deep dive. It runs end to end in one turn.

## Run cost tally

Running token tally from load: characters ÷ 4 for prose, ÷ 3 for tables / JSON / numbers; count every tool call; label "est.". Footer and last chat line: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`. Typical standalone: ~90-140k tokens, ~20 tool calls (the proxy is ~60-120k characters); ~40-60k when insider-selling hands over the proxy text.

## Fixed references

| What | Value |
|---|---|
| Universe | Companies DB `collection://dafc595f-4910-83ae-854b-87195fe454aa` (Company / Ticker / Sector / Tier). Retired IDs: SRS Workspace Link Sheet `421c595f491081bebdd1ff2f165817df`. |
| Feedback page | OpenClaw Agent Feedback `576c595f491082d689e581151461103e` (SRS-workspace copy of `33aa8833…`): "Global Feedback to be read by every agent" and "Pay & Governance Feedback" (if present). Skip the fetch when insider-selling already read it this run. |
| Anthropic Output parent | `2d0c595f4910838a82bf0110e2694937` |
| Thesis page | "[TICKER] Thesis - Revised" (or "(Clean)"); ignore URLs stored before 2026-11-23. |
| Bobby Tech Daily | `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`, collection `pay_governance`; renderer and install steps are in the `insider-selling` skill (`assets/insider_tab.js` v4, `references/artifact-tab.md`). |
| Datapoint Filter | `datapoint-filter/SKILL.md` + `references/entry-contract.md`. |
| Supabase | project `hftouzahniiwigcchvje`, table `public.research_evidence`, `mcp__Supabase__execute_sql`; `loaded_by` = `pay-governance`. |
| Script | `scripts/pg_metrics.py` (its docstring is the input schema). |

## Tools (one ToolSearch call)

`mcp__Insider_Score__get_latest_filing, mcp__Insider_Score__get_filing_content, mcp__Insider_Score__get_filing_list, mcp__Insider_Score__search_filings, mcp__Insider_Score__get_annual_incentive_plans, mcp__Insider_Score__get_longterm_incentive_plans, mcp__Insider_Score__employment_agreement_summary, mcp__Insider_Score__get_peer_group, mcp__Insider_Score__get_company_events, mcp__Insider_Score__mcevents_detailed, mcp__Canary_Data__management_background, mcp__Canary_Data__fraud_and_malfeasance, mcp__FactSet__FactSet_EstimatesConsensus, mcp__FactSet__FactSet_Fundamentals, mcp__FactSet__FactSet_GlobalPrices, mcp__Notion__notion-fetch, mcp__Notion__notion-search, mcp__Notion__notion-create-pages, mcp__Notion__notion-update-page, mcp__Supabase__execute_sql`

## Precedence

Bobby in the conversation → this skill's dated Named Overrides → the Datapoint Filter (Notion master, then installed copy) for staged rows → feedback toggles (retrieval, layout, formatting only; a rule dated after this file wins on those points; a toggle cannot change admission, the entry contract or the auto-load gate; conflicts are reported in Inputs).

**Named overrides**

- 2026-12-24 (Bobby): created. Incentive targets are always compared with Street numbers; output is tables (pay mix, how each piece is earned, targets vs Street, governance); no change-in-control section; the run's material flags auto-load to Supabase through the Datapoint Filter (upload authorization for this skill).

## Step 1: Proxy and Street numbers

- **Proxy:** use the text insider-selling saved, if handed over. Otherwise `get_latest_filing` (`formtype="DEF 14A"`) → `get_filing_content`; fallbacks: `get_filing_list` + EDGAR, then `srs-documents`, then IR site. Also check for a DEFA14A / proxy supplement after it (responses to proxy advisers, amended plans).
- **Structured plan data:** `get_annual_incentive_plans`, `get_longterm_incentive_plans`, `employment_agreement_summary`, `get_peer_group`. Use them to fill and check what you read in the CD&A; the proxy text wins on a conflict, and say so.
- **Say-on-pay votes:** the vote results 8-K (Item 5.07) for each of the last 3 annual meetings via `search_filings` / `get_filing_list`; the proxy's own "last year's say-on-pay" paragraph as backup.
- **Board and management events:** `get_company_events` / `mcevents_detailed`, 24 months; `Canary_Data__management_background` for new directors' backgrounds; `Canary_Data__fraud_and_malfeasance` for governance flags.
- **Street:** `FactSet_EstimatesConsensus` for each target metric and period (one snapshot per period: set `startDate`=`endDate`, never a monthly series), **as of the date the target was set** (the comp committee meeting or grant date, usually Feb-Mar; use the first trading day after the prior-year earnings call when the date is not given) and **today**. Pull the prior-year actual (`FactSet_Fundamentals`) and the company guide at the time (earnings release). Convert to the plan's definition (growth vs level, constant currency, adjusted metrics); when the plan's metric has no clean Street equivalent (e.g. "bookings"), use the closest one and label it.
- Price, market cap and shares outstanding from insider-selling, or `FactSet_GlobalPrices` + the 10-Q cover.

## Step 2: Read the proxy

Take, into the script's input:

- **Incentive targets** (CD&A): for the latest completed year and the current year when disclosed, each metric in the annual bonus and each PSU tranche: weight, threshold / target / max, payout curve, actual and payout earned, adjustments and discretion used, and the relative-TSR percentile goals for rTSR PSUs.
- **Pay:** Summary Compensation Table (2-3 years, every NEO), with stock awards split into time RSUs and PRSUs (the PRSU grant-date value is in the footnotes); Pay-versus-Performance table (CAP vs SCT, company and peer TSR); CEO pay ratio; one-time, retention or "mega" grants; changes to the plan design or peer group and the reasons given.
- **Gross-ups and single-trigger terms** only as governance rows if present (the change-in-control table itself is not reported).
- **Board:** size, independence, classified board, chair / CEO split and lead independent director, dual class, average tenure, directors joining and leaving in 24 months and why (retirement, activist settlement, disagreement), overboarding, committee changes.
- **Other items** (into `items`): related-party transactions, hedging and pledging policy (and pledged shares), clawback, stock ownership guidelines and compliance, shareholder proposals on the ballot and the board's response, auditor change or adverse votes, proxy-adviser responsiveness language.

## Step 3: Compute

```bash
python3 scripts/pg_metrics.py pg_input.json > pg.json
```

The script gives, per target: target vs Street at set, vs actual, vs prior-year actual and guide, implied payout and status, with one flag line per plan and metric when there are many periods (e.g. "EPS: set below Street in 3 of 4 quarters, widest Q4 −10%"); pay mix (% of total from salary, cash bonus, time RSUs, PRSUs, other; % at risk; y/y; CAP/SCT); say-on-pay support and trend; board changes in 12M / 24M; and severity-ranked flags. Write `how_earned` (component, driver, result, versus Street), `target_table` (rows of the target / actual / Street grid) and `governance` (item, detail) into the input yourself from the CD&A; add qualitative flags (discretion, metric switched after a miss, retention grant after a failed vote) as `items` with `src: "Proxy"`.

## Step 4: Write the outputs

**Content, in this order (agreed 2026-12-24), all tables:**

1. **Pay mix:** per NEO, latest year: salary, cash bonus, time RSUs, PRSUs, other (each $ and % of total), total, y/y. Under it one line: CEO compensation actually paid and 1Y TSR vs the proxy's peer index.
2. **How each piece is earned:** component · driver (metrics, weights, caps, vesting) · latest result (payout %) · versus Street.
3. **Targets vs Street:** the target / actual / Street grid by period (e.g. quarterly bonus metrics), weighted payout row. State which Street (at goal-setting or just before the print).
4. **Governance:** say-on-pay (3 years and the response), board (size, independence, chair, classified, changes in 24M with reasons), withheld votes, ownership guidelines and compliance, hedging and pledging, clawback, other items.

**Where it goes:** inside the insider-selling run, the pay-governance `artifact_doc` (plus `generated`) is written to Tech Daily collection `pay_governance` (same doc id as `insider_selling`; the Insider selling tab renders it as its fourth section), and the same tables go in the insider-selling Anthropic Output page. Standalone: Anthropic Output page "[TICKER] Pay & Governance — YYYY-MM-DD" with the same tables, the `pay_governance` Tech Daily record, and a **Pay & Governance · updated YYYY-MM-DD** toggle on the thesis page (replace an existing one; older than ~18 months moves to "Old").

## Step 5: Stage and auto-load to Supabase

Read the Datapoint Filter and entry contract first; if missing, skip and say so. Candidates (typically 0-3): incentive targets set below the Street or already beaten (`field_key` `margin_driver` or `growth_driver` when the target says what management is planning to; otherwise `shareholder_return`), say-on-pay failure or sharp drop, board changes tied to an activist or a dispute (`risk`). `source_type` `company`, `primary_source` "DEF 14A filed YYYY-MM-DD" (or the 8-K), `event_date` = filing date, `loaded_by` = `pay-governance`. Follow the filter's stored-evidence check, load gate, insert and read-back as written; "stage only" turns it off. Mark each candidate `SB #id` or `Held: reason` on the page and add the 📥 staged-row toggle.

## Step 6: Reply in chat

Short: ran cleanly or what failed, the verdict line, the 1-2 flags that matter, links, `Supabase: N loaded (IDs a–b) · H held · D duplicates skipped · F failed`, footer. When run inside insider-selling, its reply carries this.

## Failure handling

- No consensus for a metric: show the target vs prior-year actual and guide; status "n/a vs Street"; say so.
- Targets not disclosed (common for the current year): use the latest completed year and say the current-year targets are undisclosed.
- No vote 8-K found: use the proxy's statement and label it.
- Never infer a target or payout curve the proxy does not give.

## Output presentation (required)

Before anything reaches Bobby, load the `presentation` skill and apply its output contract and final check, inside this skill's layout and section order: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and row, ⚡ inflections leading, bolded skim path with YYYY-MM-DD dates, detail behind toggles. This skill's explicit layout wins on any conflict.
