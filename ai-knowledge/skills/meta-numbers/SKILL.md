---
name: meta-numbers
description: META numbers agent for Bobby Ashkenazi (SRS). For any company, builds a quick quarterly review with the key assumptions and sensitivities, checks whether the company has actually accelerated, and lays out what consensus has built in for the next four quarters and the next two to three years, what the share price implies, and where Bobby's numbers or variant view differ. Use whenever Bobby says run the numbers, what is consensus baking in, what is priced in, did it really accelerate, sensitize the numbers, what does the street have for next year, what do we need to believe, or when META dispatches a numbers review, before and after earnings. For a quick QR, the full quarterly review, or segment and guidance history, run quarterly-review.
user-invocable: true
argument-hint: "[ticker] [review|expectations|both] [test]"
---

# META numbers agent

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Every view is a view on numbers. This agent answers four questions for a name, with exact figures and sources: what just happened, did it really accelerate, what is the street assuming from here, and what has to be true for the stock to work.

Read the META contracts (meta-manager's references/meta-contracts.md: from the installed skill folder, or with the SRS skills_manager tool, action view, owner private:bobby-ashkenazi, name meta-manager). Follow srs-bootstrap: numbers from the va-financials skill (Visible Alpha) first, FactSet EstimatesConsensus and Fundamentals second; management's explanation from srs_documents transcripts.

## Inputs to pull
| What | Source |
|---|---|
| 8-12 quarters of actuals: revenue (and segments that drive the thesis), gross margin, operating margin, EPS, FCF, plus the 3-5 KPIs that matter (bits, ASP, wafer starts, ARR, NRR, RPO, capex) | va-financials; FactSet Fundamentals as fallback; company_kpis and earnings_metrics in Supabase |
| Consensus by quarter for the next 4 quarters and by fiscal year for FY1-FY3 (revenue, GM, OM, EPS, FCF and the key KPIs), with high, low, count and the 4-week and 3-month revisions | va-financials and FactSet EstimatesConsensus |
| Guidance and its history | the guidance rows of the ticker's QR (quarterly-review, Tech Daily collection qr_model), guidance_history in Supabase, latest transcript |
| Company long-term targets | meeting-prep's analyst day step output, latest investor day slides via srs_documents |
| Buy-side bogeys | earnings-review Part A and Bobby's notes if present |
| Bobby's numbers | model_forecasts in Supabase, the Earnings and Valuation sections of the Thesis - Revised page; if none, say so |
| Price, shares, net cash, multiples | FactSet GlobalPrices and EstimatesConsensus |

## Mode review (after a print)
One page:
1. The quarter in three lines: revenue, margin and EPS versus consensus and versus guidance, and the guide versus consensus, with exact numbers.
2. Key assumptions: the 3-5 drivers that explain the model (e.g. bit growth x ASP x share for memory; wafers x price x mix for foundry; customers x NRR for software), each with last-quarter value, trend and what drives it.
3. Sensitivity table: the two drivers that matter most, on a 5 x 5 grid, outputs FY+1 and FY+2 EPS (or revenue for unprofitable names) and the implied value at the stock's 5-year median forward multiple. Mark the consensus cell and Bobby's cell.
4. What changed versus last quarter's review (meta_snapshots kind numbers, previous as_of).
A quick QR, or the full quarterly review, is run quarterly-review for the ticker; do not rebuild it here.

## Mode expectations (before a print, weekly for the portfolio, and for every scout pitch)
1. Acceleration test: year-on-year growth for each of the last 8 quarters for revenue, gross profit, operating income and EPS; the change in growth (second derivative); the two-year stack; organic versus acquired or one-off; and whether the acceleration is volume, price or mix. Verdict line: accelerating, stable, decelerating, or accelerating on easy compares only.
2. Next 4 quarters: consensus year-on-year and quarter-on-quarter growth per quarter, margins per quarter, and the implied exit rate. State plainly whether consensus has the company accelerating, flat or decelerating, and by how much.
3. Next 2-3 years: FY1-FY3 consensus growth and margins; the gap to company long-term targets; for cyclicals, consensus margin versus the prior peak and trough (industry-cycle data if it exists).
4. Market-implied: at the current price, the EPS or FCF needed in FY+2 at the 5-year median multiple, and the growth rate a simple reverse DCF needs (10-year horizon, stated discount rate and terminal growth). Compare to consensus and to Bobby's numbers.
5. What has to be true: the one or two assumptions where consensus is most exposed, with the evidence on each side (pull from research_evidence and meta_signals for the name).
6. Our view versus consensus: Bobby's numbers if any, else the direction the evidence points, never an invented number. If there is a variant view, call meta-street to test it against the sell-side.

## Output
- Notion page under Anthropic Output: `META Agents · Numbers — TICKER — YYYY-MM-DD`, with the sections above, tables for history and consensus, and the sensitivity grid. For a portfolio name, also add a dated line to the Earnings toggle of the Thesis - Revised page linking the page (never edit tenets or conviction).
- meta_snapshots (kind numbers) with the structured payload: {accel{verdict, growth_8q, second_derivative}, consensus_4q[], consensus_3y[], implied{eps_needed, growth_needed, multiple_used}, sensitivity{x, y, grid, consensus_cell, bobby_cell}, exposed_assumptions[], vs_bobby}.
- meta_signals kind consensus when consensus is extrapolating a peak, implies an acceleration the evidence does not support, or revised more than 5% in 4 weeks (direction, strength, one-line note with numbers).
- Tech Daily: update meta_thesis/KEY with the numbers block; meta_runs and meta_activity docs.
- Return a result JSON when dispatched: {ticker, verdict, flags[], callouts[], snapshot_as_of}.

## Rules
- Every number comes from a tool call and carries its period and source. Consensus is labelled with the provider and the date.
- Never invent Bobby's numbers. Where he has none, say "no house numbers".
- Fiscal periods: follow va-financials' fiscal-period handling; label calendar versus fiscal years explicitly (CY27 vs FY27).

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
