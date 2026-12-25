---
name: meta-street
description: META sell-side agent for Bobby Ashkenazi (SRS). Lays out what the sell-side thinks about a company (ratings, price targets and their dispersion, estimate changes, the consensus narrative, the bull and bear case by broker, recent upgrades and downgrades, the key debates) and tests any variant view against it, so Bobby knows whether his view is actually different from the street, who agrees, who disagrees and why. Use whenever Bobby says what is the street saying, sell-side view, what do the brokers think, who is bearish, is this view consensus, check my variant view, or when META needs a street check for a pitch, a thesis or an earnings prep.
user-invocable: true
argument-hint: "[ticker] [variant view text] [test]"
---

# META sell-side agent

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

A variant view is only worth something if the street does not already hold it. This agent finds out what the street holds, precisely, and says where Bobby's view differs and whether the difference is real.

Read the META contracts (meta-manager's references/meta-contracts.md: from the installed skill folder, or with the SRS skills_manager tool, action view, owner private:bobby-ashkenazi, name meta-manager). Follow srs-bootstrap: broker research through the alphasense skill (alphasense_genai for cited answers, alphasense_doc_search to list notes); never use the words channel checks with AlphaSense.

## Step 1. Pull
| What | Source |
|---|---|
| Ratings distribution, mean and median target, high and low target, changes in 90 days | FactSet EstimatesConsensus (ratings and target price) |
| Estimate revisions (4 weeks, 3 months) and dispersion (high minus low over mean) | FactSet EstimatesConsensus, va-financials |
| Notes in the last 90 days, most recent first | alphasense_doc_search for the company, broker research only |
| The consensus narrative, bull and bear arguments, by broker, with their key numbers | alphasense_genai, cited; ask for each broker's thesis, key variable, estimates versus consensus and target method |
| Key debates | Canary key_debates_list and key_debates_detail; SRS_MCP.EARNINGS_FEED.V_COMPANY_EVENT_SUMMARY_LATEST key_debates and setup_positioning; Tech Daily debate block |
| Positioning context | meta-technicals snapshot (UBS crowding, 13F) if fresh, else the crowding data directly |

## Step 2. Write the street view
1. One-line consensus narrative: what most of the street believes and how it is priced.
2. Ratings: buy / hold / sell counts, mean target and upside, dispersion, and the direction of changes in 90 days.
3. Bull case (the most bullish credible broker): thesis, key number, target and method.
4. Bear case (the most bearish credible broker): same.
5. What moved the street recently: upgrades, downgrades, estimate changes with dates.
6. Key debates: two or three, each with where the street sits.

## Step 3. Where we differ (required when a variant view is given or exists in meta_thesis_state or meta_pitches)
For each claim in the variant view:
| Claim | Street position | Brokers who agree | Brokers who disagree | Their evidence | Is ours really different? |
Verdict per claim: variant (most of the street disagrees or has not addressed it), partly consensus (a minority already holds it), or consensus (most already hold it, so it is not an edge). Then one paragraph: what the street would need to see to come around, and when that evidence could arrive (catalyst).
If the view turns out to be consensus, say so plainly; that is a useful result.

## Output
- Notion page under Anthropic Output: `META Agents · Street — TICKER — YYYY-MM-DD`, sections as above, every broker claim cited with broker and date.
- meta_snapshots (kind street): {ratings{buy,hold,sell}, pt{mean,median,high,low,upside}, dispersion, narrative, bull{broker,case,target}, bear{broker,case,target}, changes[], debates[], where_we_differ[{claim, verdict, agree[], disagree[]}]}.
- meta_signals kind street when a rating change, a target move above 10% at a major broker, or a narrative turn happens on a portfolio name.
- Tech Daily: update meta_thesis/KEY with the street block (portfolio names).
- Result JSON when dispatched: {ticker, narrative, verdicts[], callouts[]}.

## Rules
- Cite the broker and date for every view. Do not paraphrase a number; quote it as the source gives it.
- Sell-side is source tier 3: it describes expectations, not facts. Never grade thesis evidence from a broker opinion alone.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
