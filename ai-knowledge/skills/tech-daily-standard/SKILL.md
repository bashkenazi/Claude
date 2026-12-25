---
name: tech-daily-standard
description: Bobby Ashkenazi's (SRS) build standard for every tab, view, table, chart or datapoint list in Bobby Tech Daily, and for any new dashboard or tracker he asks for. Use whenever building, changing, reviewing or checking a Tech Daily tab or any page that shows datapoints, ratings, sources or charts for Bobby, including when another skill writes to Tech Daily. Triggers on phrases like add a tab, new view, build a tracker, add a page to tech daily, does this meet the standard, check every tab.
user-invocable: true
argument-hint: "[tab or view name]"
---

# Tech Daily standard

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Bobby set this standard on 2026-12-06 after a week of corrections that kept repeating: buttons missing on some tabs, numbers without units, stale sources, standalone pages that duplicated Tech Daily. Every Tech Daily tab, view or page that shows datapoints meets all of it. The Datapoint Filter is his most important skill, and this standard exists mainly to feed it: every rating and reason he gives must reach the filter's calibration.

Artifact: Bobby Tech Daily, https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc. Page database collections named below are in that artifact.

## The checklist

Run it before publishing any change and report it as a table (item, pass/fail, where). A failed item is fixed before publishing, or named to Bobby as a gap.

1. **Every datapoint is rateable.** Each datapoint row, card, bullet, table row, ledger line or chart callout carries the shared rating group from rg.js: Read, ✉ Weekly, ▲ Strong, ▼ Weak, ★ Most important, ✕ Not relevant, 💬 Feedback. Every rating opens a why box. Ratings write dp_strength; every rating and every note also writes dp_filter_feedback (fb-<id> for ratings, cm-<id> for comments, status new). Most important also feeds the Karthik update. Use rg.js (window.__RG); never add a second rating system to one tab.
2. **Read once, read everywhere.** Marking a datapoint read marks it read on every tab, including the same story worded differently (the RDX fuzzy matcher: same company, same number). Read rows grey out but stay findable.
3. **Positive and negative are colour-coded.** Every number or row with a direction is green (positive) or red (negative) for the business, with neutral in grey or blue. Use the page tokens (c-pos, c-neg), never ad hoc colours. Changes tables show the sign.
4. **Sources are dated.** Every source list or table states what the source is, what it captures, cadence and lag, **last published** date and **next expected** date. A datapoint shows its source firm and event date (YYYY-MM-DD).
5. **Numbers state their units.** Every figure says its unit and basis ($bn, %, y/y, GW IT vs gross, tokens per month, annualised vs reported). An index or rebased series is labelled as an index with its base. Never show a bare number Bobby can misread (the 222 vs 81 ARR confusion of 2026-12-04).
6. **Filters where lists are long.** Long lists get filters Bobby uses: Strong / Weak / Not relevant, positive / negative, size (e.g. MW), date, ticker, and sortable columns.
7. **Kept current by a scheduled task.** Any tab with data names the scheduled task that refreshes it and shows an as-of date. If none exists, propose one to Bobby (he approves scheduled tasks). The System check task watches its freshness.
8. **Built as a Tech Daily tab.** New views go inside Tech Daily (a tab, sub-tab or view), reading the page database live, not as a standalone artifact, unless Bobby asks otherwise.
9. **Reuse SRS data first.** Before building a dataset, check Ade's SRS apps data (apps.srsinvest.com/ai via the SRS MCP s3 tool), Supabase research_evidence and existing Tech Daily collections. Borrow and cite rather than rebuild.
10. **Every tab checked.** After a change, load every affected tab (and for rating changes, every tab) in the artifact emulator and count datapoints without the rating group. Zero is the bar. Report the count per tab.

## Stocks page template (company pages, Bobby 2026-12-24)

The Stocks tab company page is rendered by std.js (`window.__stdView`) from the page database. Pilots are LSCC and QLYS; do not roll the layout out to other names until Bobby says the template is final. Any change Bobby asks for on a Stocks page is made on the page and, where a skill writes that section, in that skill too.

**Look and layout (every sub-tab)**
- Clean, modern panels (rounded cards, system font, sentence-case headers, chevron toggles), colour coding and wrapped text in tables; run sections through the presentation skill.
- A sticky jump bar of links to every top-level section, on every sub-tab.
- Every section that has not run shows a Run button naming its skill. Run buttons fire the Tech Daily routine (`trig_016XHWMU5iFnTSewgLzdeERi`) with a "SKILL RUN requested" message and record `skill_runs/<KEY>__<skill>`.
- Content that is not a datapoint (business description, products, value proposition, pitch bullets, valuation text, broker price targets, beat tables) is wrapped in `data-norg` so it gets no rating buttons. Datapoints keep the full rg.js group (item 1 above).

**Data contracts (what each skill writes)**
| Section | Collection / field | Owner skill | Shape |
|---|---|---|---|
| Pitch (Thesis) | `stock_std/KEY.pitch_b` | thesis-builder / initiation-optimized / elevator-pitch | `[[label, bold takeaway, detail], ...]`; labels like Growth drivers, Valuation, Catalysts, Thesis breaks if; when consensus moved, state the % change (old → new) |
| Tenet edits | `stock_thesis_edit/KEY` | Bobby (page) | `{edits:{i:{tenet,conviction,note,hidden}}, added:[...]}`; skills read it and never overwrite it; show Bobby's version beside Claude's |
| Business brief | `stock_std/KEY.biz_brief` | initiation-optimized | `{lede, products[], money[], vp[], cust[], segcomm[]}`, each a short bullet; segment commentary renders under the segment chart |
| Guidance | `stock_std/KEY.guide` | print-tables / meeting-prep (analyst day) | FY guide rows grouped by FY; `fy_bounds` for bold FY lines; `ltm` = analyst-day / LT targets matrix `{cols:[[date,event]], rows:[[metric, ...cells]]}`, company-specific metrics allowed |
| Earnings review | `__EARN` / `__FULL` | earnings-review | quarter dropdown; full review shown; "Street" and "Bogey", not icons |
| Beat table | init-fin block in `stock_deep/KEY` | initiation-optimized | bold headings, period and % beat; 🟢🟢 ≥5%, 🟢 beat, 🔴 miss, 🔴🔴 ≤−5% |
| Valuation | init-val block | initiation-optimized | bullets, not a paragraph |
| Management | `stock_mgmt/KEY` rows | meeting-prep | each row also carries `sw`, a ≤12-word summary; the page builds a variable × earnings-call matrix, colour-coded by tone, above the dots table |
| Canary questions | Management tab toggle | meeting-prep | accounting and insider-behaviour questions in one toggle; work important ones into existing variables |
| Insiders & governance | `insider_selling/KEY` | insider-selling (+ pay-governance) | the tab renders the skill output; Canary questions do not live here |

**Checklist additions for a Stocks page change:** jump bar present on each sub-tab; zero rating buttons inside `data-norg`; Run button on every not-run section; LSCC and QLYS both load every sub-tab without a grey screen.

## Routines tab (Bobby, 2026-12-24)

The Routines tab shows run status, not datapoints: no rating or Source buttons there (rg.js and src.js skip `#v-routines`). Every problem it shows (System check ✗ / ! rows, Failed or Missed routines, the refresh log's attention and real not-updated lines, ✗ / ! checklist steps) carries a Resolve button (rt/resolve.js): open a new chat with a prefilled prompt, copy the prompt, re-run the routine, or go to the place that fixes it (connectors, last run log, the routine's page). New problem types added to the tab get the same button.

## Today tab (Bobby, 2026-12-24)

The Today tab is for getting through every datapoint. today/process.js puts a Window bar first (1-7 days, driving the page's global window so META callouts, the callout columns, thesis watch and themes all use it) and a Positive / Negative / Inflections multi-select. Rows that any writer puts on Today carry a direction (`data-pdir` pos / neg / inf / mix, or a `.stripe` class) so the filter works. META callouts on Today show every open callout created or updated in the window. Acknowledge, Read, Acted, Dismiss and Reviewed all count as processed and hide the item on every processing tab (Today, META, Team calls). The daily market bullets are colour-coded (a `tone` field wins; otherwise wording). The "Macro · prices to" block is hidden on Today; "Macro indicators, explained" stays. Every theme card shows a one-line "The theme:" explanation, written once and cached in page db theme_explain; digests that write themes should state the underlying trend in their first clause.

## Where ratings go

- dp_strength/<id>: {strength strong|weak|irrelevant, most, why, text, tab, at}
- dp_filter_feedback/fb-<id> and cm-<id>: {verdict strong|most_important|weak|not_relevant|comment|missed, why, text, sb, tab, section, at, status new}
- The daily calibration task (Datapoint Filter calibration, 6:47 PM ET) syncs these to the Notion page OpenClaw Agent Feedback, Datapoint Filter toggle, and writes dp_filter_scorecard (latest, rerun_latest), shown on Health.
- Supabase research_evidence.loaded_by names the skill that loaded each row so ratings score the right digest.

## When another skill writes to Tech Daily

A skill that adds rows to a Tech Daily collection includes, per datapoint: a stable id, the text, Supabase id(s) when loaded (sb), source firm, event date, direction (positive / negative / mixed) and units in the text. That is what lets the page apply items 1 to 5 without extra work.

## Report format

End every Tech Daily change with:

| Standard item | Pass | Note |
|---|---|---|
| 1 Rateable | ✓ / ✗ | tabs checked, rows without buttons |
| ... | | |

then one line on anything that failed and why.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
