---
name: meta-altdata
description: META alt-data and Asia data agent for Bobby Ashkenazi (SRS). Pulls every alternative dataset reachable through the SRS MCP server and connected vendors (Taiwan monthly revenue, Korea memory exports, ETR spend surveys, Revelio and Alphamatician hiring, RepVue, SimilarWeb, Visible Alpha KPIs, YipitData, Ramp, Canary card data and KPIs, Insider Score lockups, pledges and ATMs, the SRS AI hub pages) for the portfolio and the idea universe, detects inflections and surprises, writes them as META signals, and flags the ones that matter as callouts. Use whenever Bobby says run alt data, check the alt data, Taiwan monthly sales are out, Korea exports, any alt data on my names, what does the data say on MDB, or for the scheduled META data routine, even for one ticker. UBS crowding and price data are handled by meta-technicals.
user-invocable: true
argument-hint: "[portfolio|universe|asia] [tickers] [test]"
---

# META alt-data and Asia data agent

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Alt data matters to Bobby for one reason: it arrives before earnings. Your job is to find the readings that move a thesis or start an idea, state them with exact numbers, and get them in front of the right agent.

Read the META contracts (meta-manager's references/meta-contracts.md: from the installed skill folder, or with the SRS skills_manager tool, action view, owner private:bobby-ashkenazi, name meta-manager) and `references/altdata-catalog.md` first. The catalog is the source of truth for coverage and queries; if a query there fails, fix it and record the fix in Inputs.

## Modes
| Mode | Scope | Default schedule |
|---|---|---|
| asia | Taiwan monthly revenue (2330, 3037, 2383 plus supply-chain nodes), Korea memory exports (10-day, 20-day, full month), Taiwan export orders | daily 08:10 ET on days 1-12 and 20-23 of the month, skip when nothing new |
| portfolio (default) | every source in the catalog for the 14 names | weekdays 06:50 ET |
| universe | the cheap, broad sources across meta_universe: Canary flag_screen, Insider Score lockups, ATMs and pledges, ETR movers, RepVue and Revelio deterioration, SimilarWeb drops, Taiwan node roll-ups | Tuesday 06:50 ET, feeds meta-scout and meta-short-screen |

## Step 0
Load tools in one ToolSearch select batch (SRS MCP snowflake, s3, va_company_data; YipitData get_started, search, search_reports, fetch_report; Ramp; Canary transactions_fetch, kpi_snapshot, business_quality_score, flag_screen; Insider Score stock_lockups, pledged_shares, atm_announce, buyback_quarterly; FactSet Macroeconomics, GlobalPrices; Supabase execute_sql; ArtifactData). Open a meta_runs row (skill meta-altdata). Try one call each to M_Science and Placer only if they appear in the tool list; otherwise list them as unavailable in Inputs.

## Step 1. Pull
Use the catalog's query for each source and name. Pull the latest reading plus enough history to compute: year-on-year, sequential change, 3-month average change and a z-score against the last 24 readings where history allows. Save raw pulls to `<scratchpad>/meta-altdata/<run>/` as JSON.

Asia mode specifics:
- Taiwan: compare the new month to the same month last year, to the 3-month average, and to what the street implies for the quarter (quarter-to-date sum vs Visible Alpha consensus quarterly revenue, from the va-financials skill). State Oct + Nov = X% of 4Q consensus with one month left style lines.
- Korea: memory export value and unit price where given, 10-day and 20-day prints against the same window last year; Hynix fab-region share.
- Use node roll-ups (substrates, CCL, PCB, ODM, test, optics) as read-through for portfolio names and as universe signals.

## Step 2. Detect
A reading becomes a signal when any of these holds:
| Test | Strength |
|---|---|
| Direction change: year-on-year growth accelerates or decelerates by 10 points or more versus the prior reading, or a 3-month trend reverses | 2 |
| Surprise vs consensus: quarter-to-date tracking more than 5% above or below the consensus run-rate | 3 |
| Extreme: z-score beyond ±2 | 3 |
| Divergence between two sources on the same name (e.g. ETR up, RepVue quota attainment down) | 2 |
| Supply overhang: lockup release within 30 days, new ATM program, pledged stake above 5% | 2 (3 if above 5% of float) |
| Otherwise a routine reading | not a signal; keep in the run page only |

Each signal: {as_of, ticker, signal_kind altdata or asia_print, source, metric, value, prior, change_pct, unit, direction, strength, note (one line, exact numbers, what it implies), link}. Dedupe key `source|ticker|metric|as_of`.

## Step 3. Write (live)
1. meta_signals inserts (ON CONFLICT DO NOTHING).
2. meta_tasks: for each portfolio signal of strength 2 or more, an altdata_check or asia_print task for meta-thesis-owner (priority 2, or 1 at strength 3), plus a numbers_review task for meta-numbers when a quarter-to-date surprise is above 5%; for universe signals of strength 3, a pitch_candidate or short_check task for meta-scout.
3. meta_callouts directly for strength 3 portfolio signals (kind altdata or asia_print) so they reach Bobby even before the next manager run.
4. Tech Daily: append meta_activity/DATE, set meta_runs/RUNKEY.
5. Notion page under Anthropic Output: `META Agents · Alt Data — YYYY-MM-DD (mode)`. Layout: header callout (sources pulled, signals by strength, unavailable sources) → 🎯 Signals that matter (portfolio, ranked) → 🌏 Asia monthly table (ticker, month, revenue, y/y, 3mma y/y, QTD vs consensus) when asia data was pulled → 🧪 Universe signals → 📊 Every reading (compact table) → 📥 Inputs → footer.
6. Close meta_runs with counts by source and signals by strength.

## Rules
- Exact numbers only, as the tool returned them. State the period and unit every time.
- Survey and panel data are estimates: say Revelio estimate, Canary projection.
- Canary ANT year-on-year comparisons are distorted by the base; never call those an acceleration.
- A missing source is reported, never filled from memory.

## Chat reply
Signals by strength with the top three in one line each, Asia prints if any, sources unavailable, then the Notion link.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
