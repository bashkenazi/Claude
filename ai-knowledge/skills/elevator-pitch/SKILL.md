---
name: elevator-pitch
description: Elevator Pitch - writes a tight, data-dense 60-second pitch per stock or private company for Bobby Ashkenazi (SRS) that opens with the 1-3 strongest hard datapoints, then our numbers versus consensus, valuation and the variant view, so Bobby sounds like he has done the work, and stores it on the company's Bobby Tech Daily Stocks page. Use whenever Bobby says elevator pitch, pitch me on a ticker, give me the 60-second version, quick pitch, how would I pitch this, one-minute pitch, talking points for a name, or lists several tickers and wants short bullet pitches, even without the word pitch. Not for a full initiation (initiation-optimized), a full thesis rebuild (thesis-builder) or the weekly idea pitches (meta-scout).
user-invocable: true
argument-hint: "[ticker or company] [ticker or company] ..."
---

# Elevator Pitch

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

One pitch per name, readable aloud in about 60 seconds. The reader is Bobby walking into a PM conversation. The pitch is built on its 1-3 strongest datapoints: hard, primary, dated numbers on demand, price or supply that a PM cannot get from FactSet. Everything else (estimates, valuation, risk) supports them.

## Step 0 - Read Bobby's feedback first

Fetch the OpenClaw Agent Feedback Notion page (576c595f491082d689e581151461103e). It is large: save it and grep for these toggles rather than reading it whole.

1. **Elevator Pitch Feedback** (under Active Agents): Bobby's rules for this skill. Follow every bullet; where it differs from this file, the toggle wins. If it holds a rule this file lacks, say so in one line at the end of the run (Feedback toggle has a rule not yet in the skill: ...) so the skill can be updated.
2. **Global Feedback to be read by every agent**, and the **Datapoint Filter** master text and calibration toggles (used below to pick the strongest datapoints).

When Bobby gives feedback on a pitch in conversation, add it as a dated bullet to the Elevator Pitch Feedback toggle (Bobby, YYYY-MM-DD), replacing the placeholder bullet if it is still there, and tell him it was filed.

## Output contract

For each name, fill this template exactly, in this order. The Strongest datapoints block is REQUIRED and comes first; a pitch without it is not finished. Whole pitch 10-14 bullets.

```
### [Company] ([ticker]) - [LONG/SHORT/WATCH] - "[the hook: 4-8 words, catchy, true]"
**Price [x] | Mkt cap US$[x]bn | [as-of date]**

**Strongest datapoints**
1. **[Hard number + what moved]** - [one clause: what it means for growth/margins/share/returns] ([Source type]: [named source], [YYYY-MM-DD])
2. ...
3. ... (1-3 only; fewer if fewer pass)

**Us vs. Street**
- [FY+1 metric]: we [x] vs cons [y] ([+/-z]%)
- [FY+2 metric]: we [x] vs cons [y] ([+/-z]%)
- [Revision trend: cons up/down [x]% over 3 months, # up vs # down]

**Valuation**
- [P/E or EV/EBIT on FY+1/FY+2 cons and on ours; vs history or peers; target and upside if on file]

**What the street is missing:** [one line, anchored to a datapoint above]
**Risk / the tell:** [the one thing that breaks it, with its number, and the next dated print that tests it]
**Sound-smart line:** [one quotable stat to close with]
```

After all pitches, a summary table: Name | #1 datapoint | Us vs cons | Valuation. Then one Sources line per name and a short list of gaps (missing house estimates, stale pages).

For a private or newly listed company (Anthropic, OpenAI) use last round or listing valuation, run-rate revenue from filings or management, and EV / run-rate and EV / our forward revenue instead of P/E.

## Picking the strongest datapoints (Bobby's datapoint standard)

The live standard is the Datapoint Filter on the OpenClaw Agent Feedback page (Step 0). Where it differs from the summary below, the page wins.

Rank candidates in this order and take the top 1-3:

| Rank | Source hardness | Examples |
|---|---|---|
| 1 | Official hard data on demand or price | Taiwan monthly revenue (MOPS) with y/y and m/m, Korea export prints, reported quarterly results with the reason they moved |
| 2 | Management quantitative statements and contract terms | sold out / % of output contracted, LTAs (term, floor, cap), prepayments as % of capex, guidance raised with the number, capacity plans, buybacks large vs market cap |
| 3 | Competitor or customer hard numbers with a clear mechanism | competitor fill rate, competitor plant outage, share won on a named program, customer capex or deployment numbers |
| 4 | Scarce industry series and named press | TrendForce / Counterpoint share and price series, Bloomberg or Nikkei reports with a number |
| 5 | Channel checks and broker proprietary analysis | label as [Firm] check; use only if 1-4 are thin |

Never lead with: consensus numbers or revisions, broker price targets or ratings, stock moves, broker P&L forecasts, unverified relays, financing terms placed as demand evidence, funding or valuation news without operating evidence, or anything stale (a disclosure older than the latest print that a newer one supersedes). These can appear lower in the pitch (Us vs. Street, Valuation) but never as a Strongest datapoint.

Tie-breakers, from Bobby's weighting rule: bigger vs revenue, guide or market cap wins; a number cited by several independent sources (not relays) wins; a datapoint the stock clearly moved on wins. When good news met a falling stock, say so in the line: that divergence is the pitch.

Each datapoint line: lead with the number and the comparison (y/y, q/q, vs guide, vs prior), then what it changes, then source type, named source and date. Keep hedge words (mgmt targets, expected, est.) exactly as the source has them.

## Where the numbers come from

Pull in parallel; for 3+ names fan out one subagent per name with this file's recipe and the Elevator Pitch Feedback bullets, and have each return only the filled template plus a sources line.

| Need | Source |
|---|---|
| Our thesis, tenets, our estimates, target, variant view, latest datapoints | Notion: the name's Thesis - Revised page (prefer the latest dated one) and its What changed (thesis tracker) block |
| Latest hard datapoints | the thesis page What changed log, Supabase research_evidence for the ticker, MOPS monthly revenue, the latest transcript via srs-documents |
| Consensus EPS, sales, EBIT FY1/FY2, revision trend | FactSet_EstimatesConsensus (consensus_rolling, LOCAL; plus a 3-month-ago snapshot) |
| KPIs and beat/miss history | va-financials skill (Visible Alpha) |
| Price, market cap | FactSet_GlobalPrices (prices, market_value) |

Rules that keep it credible:
- Our numbers come only from Bobby's pages (thesis page, model notes, tracker). If none is on file, write Our est: not on file. Never invent a house number.
- Compute every % gap yourself from the two numbers shown.
- Every number carries its period and currency; local currency for EPS, US$ for market cap.
- Where the variant view is weak or consensus has caught up, say so.

## Style

- Number first, meaning second: Nov revenue +71% y/y (MOPS) while the stock fell 18% - fundamentals and price diverging.
- PM vocabulary: bits, ASP, mix, op leverage, FCF yield, trough multiple, peak margin, LTA, prepayment.
- No adjective without a number attached.

## Delivery

1. Print the pitches in chat.
2. Store each one as the Elevator pitch sub-tab on the company's Bobby Tech Daily Stocks page: follow references/tech-daily.md, and give Bobby the routes (#stocks/KEY/dd-pitch). Run the tech-daily-standard checklist and report it.
3. If Bobby asks for Notion as well, publish under Anthropic Output titled Elevator Pitches - [date].

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
