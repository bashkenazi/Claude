# Auditing an analyst's Notion idea page

The audit grades what the analyst has on their page against the same 67 items, plus the core
position standard from SRS Analyst Guidelines (Notion: SRS Analyst Guidelines - New Checklist).
It grades only the analyst's work: do not credit what is on Bobby's Stocks tab, and do not write
to the Stocks tab.

## Core standard (check these first; they lead the report)

| # | Check | Pass when |
|---|---|---|
| 1 | Key variables named | 1-5 variables that decide the stock are stated explicitly |
| 2 | Evidence per variable | under each variable, datapoints that are dated, sourced and current (latest within 90 days for a held name) |
| 3 | Conviction | a 1-10 conviction is stated |
| 4 | Variant perception | our numbers vs Street (and bogey), or a positioning / narrative difference; 2 of 3 |
| 5 | Debate | bull and bear case; narrative today vs in 12 months |
| 6 | Memo order | business description, industry, definitions, thesis (2-6 tenets), valuation, risk/reward, work plan |
| 7 | Initiation support | model (QR page), comp sheet, 1-2 sell-side analysts who had it on the road, met the company in the last quarter, data sources checked, industry share data |
| 8 | Thesis hygiene | thesis-worthy datapoints only, updates say stronger / weaker / unchanged, no restating known facts |

## Item grading

Grade each of the 67 items with the same statuses as fill mode. For the analyst, `hum` items (calls
and meetings) are graded on whether the page records that the call happened, with a date.

## Report template

```
# [Company] idea page audit · [analyst] · [date]
Verdict: [ready to pitch / needs work / early]. [One sentence: the single biggest gap.]

Callouts: 🟢 the strongest part of the page · 🔴 the biggest gap · 🔴/🟢 what changed since the last audit, if any

## Core standard
🟢/🔴 per check, one line each with what is there or missing.

## Checklist · [pct]% · [done] done · [part] partial · [todo] to do
Required for initiation still open: [items]

## By section
[Section] [done]/[total]: the 1-2 most important gaps, as the questions the analyst should answer.

## Next three things to do
1. ...

## Inputs
Pages read (with last-edited dates), sub-pages not reachable, feedback toggles read, rule conflicts.

Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)
```

Publish it as a page under Anthropic Output (`2d0c595f4910838a82bf0110e2694937`) titled
[Company] idea page audit - [analyst] - [date], with a link to the idea page, then give the link and
the verdict line in chat. Never edit the analyst's page or comment on it unless Bobby asks for that
specific action.
