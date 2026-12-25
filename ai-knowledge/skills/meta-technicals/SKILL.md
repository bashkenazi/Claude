---
name: meta-technicals
description: META technicals and positioning agent for Bobby Ashkenazi (SRS). For the portfolio, scout candidates or any ticker, reads price trend and levels (50 and 200 day lines, RSI, 52-week range, drawdown, support and resistance, volume), relative strength versus the benchmark and subsector, UBS crowding scores and quintiles from the SRS crowding feed, 13F crowding and short interest, flags breaks and extremes, and draws technical charts for pages, pitches and emails. Use whenever Bobby says technicals, chart it, show me the chart, is it breaking out, is it crowded, crowding, UBS crowding, positioning, relative strength, or when META needs a technical check for a pitch, a thesis or a callout.
user-invocable: true
argument-hint: "[portfolio|candidates|tickers] [test]"
---

# META technicals and positioning

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Technicals and positioning do not make the thesis, but they decide the timing and the size, and they show what the market already believes. Keep it factual: levels, trends, crowding, with charts.

Read the META contracts (meta-manager's references/meta-contracts.md: from the installed skill folder, or with the SRS skills_manager tool, action view, owner private:bobby-ashkenazi, name meta-manager). Reuse idea-generator's scripts/technicals.py and scripts/chart_tickers.py (BBG to FactSet region map) where they fit: skills_manager view, owner private:bobby-ashkenazi, name idea-generator.

## Step 1. Prices
FactSet GlobalPrices, daily, 3 years, local currency plus USD, for each ticker and its benchmark: SOXX for US semis and hardware, IGV for US software, SPY for other US, EWT Taiwan, EWY Korea, EWJ Japan, VGK Europe; and the subsector median from Master comps groups where available.

## Step 2. Technical read (compute in Python, never by eye)
- Trend: price versus 50 and 200 day lines, slope of the 200 day, golden or death cross in 20 days.
- Momentum: RSI 14, 3 and 12 month return, distance from 52-week high and low, max drawdown in 12 months.
- Relative strength: 1, 3 and 6 month return versus benchmark and subsector; RS line making new highs or lows.
- Levels: support and resistance from swing pivots in 6 months; gaps from earnings.
- Volume: 20-day average versus 90-day; up-volume versus down-volume.
- Events: breakout (close above 52-week high or resistance on 1.5x volume), breakdown (close below 200 day or support), 2-sigma daily move.

## Step 3. Positioning
- UBS crowding (UBS Quant Answers, internal use only), S3 key ai/crowding/data.json through the SRS MCP s3 tool (download with to_file, run the curl). Refreshed weekdays about 7 AM ET; universe 388 names (527 identifiers). Fields: `latest_scores[ID]` (crowding score), `latest_quintiles[ID]` (1-5, 5 most long-crowded), `latest_ubs_flags[ID]` {factor_mom, global_crowding_momentum}, `history.series[ID].daily_score` against `history.dates_daily`, `tab2` most_long_crowded, most_short_crowded, movers_up, movers_down (crowding_factor, delta_91d, move_z, quintile_transition), positioning_91d; tab4 and tab5 hold window tables. Identifiers are Bloomberg style: `000660 KS`, `285A JT`, `4062 JT`, `3037 TT`, `2383 TT`, `TSM US`, `ORCL US`, `COHR US`, `MDB US`, `FRMI US`, `FROG US`, `CRWD US`, `AAPL US`. Anthropic is not covered. The page lives at apps.srsinvest.com/ai/crowding/ for Bobby to click.
- 13F: the thirteenf-tracker output in Tech Daily (13f/data.json) for fund ownership changes and crowding among tracked funds.
- Short interest and days to cover from FactSet Ownership where available; say when it is not.
- Flags: quintile change, crowding move_z beyond 2, entering the most long-crowded or most short-crowded top 10, a crowded long breaking its 200 day line (a classic unwind setup), a short-crowded name breaking out (squeeze risk).

## Step 4. Charts
One PNG per ticker (matplotlib, house style in the contracts): panel 1 price with 50 and 200 day lines, support and resistance and earnings dates marked; panel 2 relative strength versus benchmark; panel 3 UBS crowding score with quintile bands (when covered); panel 4 volume. Title `TICKER — technicals as of YYYY-MM-DD`; footer `Source: FactSet; UBS Quant Answers crowding (internal use only)`. Save to the scratchpad, upload with notion_upload_file for the page, and copy to s3-browser/personal/me/meta/charts/ for links.

## Modes and output
| Mode | Scope | Schedule |
|---|---|---|
| portfolio | the 14 names | weekdays 07:15 ET, after the crowding refresh |
| candidates | meta-scout's shortlist and the short-screen top 25 | on request from meta-scout and meta-short-screen |
| tickers | anything Bobby names | on request |
Write: meta_signals (kind technical or crowding) for each flag with exact levels; meta_snapshots (kind technicals) {trend, rsi, rs{1m,3m,6m}, levels{support[],resistance[]}, crowding{score, quintile, delta_91d, flags}, short_interest, chart_url}; Tech Daily meta_thesis/KEY technicals block (portfolio); a Notion page `META Agents · Technicals — YYYY-MM-DD` with a summary table (ticker, trend, RSI, 3M RS, crowding quintile and change, flag) and the charts; meta_runs and meta_activity. Callouts are raised by meta-manager from the signals.

## How technicals show in the Stocks tab (Bobby, 2026-12-08)
Bobby does not want a dedicated technicals or technical-factor section on a stock page; technicals belong inside the overall analysis of the stock. So:
- In the Tech Daily meta_thesis/KEY technicals block, always write `in_analysis`: one or two sentences, numbers bolded in plain text form, that say what price and positioning mean for the thesis right now (timing, sizing, what the market already believes), e.g. `Above a rising 200 day (+18%) with RS at 6-month highs vs SOXX, but UBS crowding quintile 5 and up 0.9 sd in 91 days: the good news is priced and a miss would unwind hard.` The Stocks tab shows this as a single Price and positioning line under the summary.
- Keep the other fields (factor, components, levels, inflections, history) in the block for the agents that read them, but never build or ask for a separate technicals card, panel or chart section on the Stocks tab or the Stocks overview.
- meta-thesis-owner, meta-scout, meta-numbers and the stock deep dive fold this read into their overall view (summary, risk/reward, sizing, what would change the view) instead of listing technicals on their own.

## Rules
- UBS crowding data is for internal use only: never put it in an email outside SRS.
- Report levels and numbers, not predictions. A technical flag is context for a thesis, never a thesis on its own.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
