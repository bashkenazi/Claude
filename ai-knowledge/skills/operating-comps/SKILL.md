---
name: operating-comps
description: Operating comps builder for Bobby Ashkenazi (SRS Investment Management). Takes a sub-sector peer group (or a ticker, resolved to its peer group), maps each peer's Visible Alpha KPIs, and publishes a live Claude artifact that pulls VA actuals + consensus through the SRS MCP connector every time it opens - one page, one tab per peer group, metric-first blocks (Absolute, y/y, q/q, group total, peer median), calendarized quarters, slidable window, company/metric filters and an optional highlighted company. Excel output only when Bobby asks for it. Use whenever Bobby says "opcomps [sector]", "operating comps for [sector/ticker]", "comp [ticker] vs peers", "peer comp [ticker]", "how is [ticker] doing vs peers", "build a comp sheet / comp page for memory/semicap/optical/...", "add [group] to opcomps", "refresh opcomps", or asks to put a peer group's revenue, margins, capex, FCF or sector drivers (bits, ASP, cloud revenue, utilization, backlog) side by side, even if he doesn't say "comps".
---

# Operating Comps

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads until the final output is delivered. It is an **estimate** (the chat environment exposes no token meter), so always label it "est." and never present it as exact.

- **Tool calls (N):** count every tool call: MCP tools, Outlook/Notion/Slack, search/fetch, bash, file and skill reads.
- **In:** for every tool result and every file or skill read, add its approximate size in tokens: characters ÷ 4 for prose, characters ÷ 3 for tables, JSON or number-dense output. Use any size the tool reports (bytes, characters); otherwise estimate from length.
- **Out:** add the approximate size of everything written: tool inputs (page bodies, SQL, JSON, file contents) plus chat replies.
- Round to the nearest 1k (use 0.1k under 10k).
- **Report it** in the timestamp footer and as the last line of the chat reply: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`. If this skill otherwise has no footer, add this line at the end of its output.
- **Multi-turn runs** (a confirm or "continue" step): carry the tally forward and report the cumulative total.
- **Sub-step runs:** if this skill is being run inside another skill, do not print a separate line; the parent skill's tally includes this work.

**The point of the page:** (1) see which peers are doing best, and (2) check whether the thesis is being expressed in the best company. Every layout and metric decision serves those two questions.

**Output:** a live published artifact (one page, peer groups as tabs) that calls `va_company_data` through the viewer's **SRS MCP** connector on open, caches for a day, and has a "Refresh from Visible Alpha" button. Bobby wants the artifact, not Excel. Build the `.xlsx` (legacy path at the end) only if he explicitly asks for Excel.

Numbers come only from Visible Alpha. Growth, margins, annuals, totals and medians are computed in the page from VA rows. Never embed VA values in the page: it holds the KPI mapping, not the data.

## Inputs (resolve before mapping)

| Input | Default | Notes |
|---|---|---|
| Peer group | `references/peer_groups.md` | Ticker given → its group. Unknown ticker or group → ask Bobby once. |
| Highlight | **None** | Never pick a "target" for Bobby. The page has a Highlight dropdown defaulting to None. |
| Metrics | `references/sector_metrics.md` | Bobby's named metrics override. Most important metric first. |
| Window | 1Q24 → 4Q28, 20 quarters | A range Bobby gives sets the defaults; the page slides it anyway. |

**Reuse before re-mapping.** If `references/groups/<group>.json` exists, it is a validated mapping: start from it and only re-check KPIs Bobby questions or that come back empty. Memory is done (`references/groups/memory.json`, 7 peers, 21 blocks, 83 VA calls per full load).

## Step 1 - Resolve peers

`va_company_data(action="resolve", company="<Bloomberg ticker>")` (`"MU US"`, `"000660 KS"`, `"285A JP"`). Never a bare ticker. Auto-pick the candidate whose `bloomberg_ticker` matches exactly; ask only when none does. Validate against the gotchas in `references/peer_groups.md`. Record `va_company_id` and reporting currency. Show one compact ticker → VA name → id table at the end, not every `display_message`.

## Step 2 - Map KPIs (per peer)

`list_kpis(va_company_id, search=[...], period_type="QTR")`. `search` is ILIKE ANY, so pass **several exact-ish names in one call** (e.g. `["Gross profit/(loss)", "Operating income/(loss)", "Free cash flow", "Purchases of property", "operating activities"]`) instead of one call per metric. A bare `"Revenue"` returns 20-40 lines; use it once per peer, last.

Pick by these rules, in order:
1. Exact or closest name (`Revenue` beats `Revenue - Traditional`). Skip `Seq. growth`, `mix`, `cost of revenue`, `% of`, `per share` and `Analyst published` variants unless that is the metric. **FCF per share is not FCF.**
2. Highest `period_count` among equally close names.
3. **Currency pairs.** KR/JP names carry each line twice: a local-currency line and a USD line marked `($)` or, for ASP / cost per bit / revenue per bit, the same name **with a trailing space** (e.g. Hynix `"ASP - DRAM - 1Gb eq "`). Use the USD line for $ blocks, ASPs and cost per bit. Confirm the first trailing-space line per company with one `kpi_data` call (magnitude, e.g. DRAM ~$1/Gb in 2026, not ~1,500 KRW).
4. **Like-for-like ratios.** Margins divide numerator and denominator in the same currency. If a peer's profit/cash lines are only local, pull the local revenue line too and mark both local (`l=1`); the page converts at implied FX.
5. **Implied FX.** For each non-USD peer define an `fx` pair = a USD line ÷ the same line in local currency (Hynix/Samsung: DRAM revenue `($)` ÷ DRAM revenue; Kioxia: `Revenue ($)` ÷ `Revenue`). Local flows are converted per quarter at that rate. No outside FX source.
6. **Conglomerates.** Use the relevant segment (Samsung: `Revenue - Memory`, `Operating income/(loss) - Memory`, `Capital Additions - Memory ($)`), flagged. If the segment lacks a line (Samsung GP/FCF/CFO), leave it unmapped rather than mixing in consolidated numbers.
7. **Spin-offs / pure-plays.** Flag history that double-counts (WDC revenue includes Flash before the Feb-2025 Sandisk spin; WDC NAND lines are pre-spin only). Pure-plays may use total revenue as the segment (Sandisk, Kioxia = NAND), flagged. Blocks where this would double count get no group total.
8. **Segment ratios only where the segment exists.** e.g. HBM % of DRAM only for DRAM makers.
9. Closest-with-a-flag: an imperfect match is used with a note, never silently. Nothing plausible → leave it out (shows NOT FOUND in the KPI log).
10. **No valuation blocks** (market cap, EPS, P/E, BV, P/B): VA KPI data has no share price. Say so rather than deriving.

Margins are always built as ratios of pulled lines, never VA `% margin` lines.

## Step 3 - Write the group config

Write `work/<group>.json` per `references/config_schema.md` ("Artifact config"): peers (`t`, `name`, `id`, `ccy`, optional `fx`, `series`), blocks (`k`, `title`, `unit`, `kind`, `g`, `rows`, optional `total`, `abs`, `role`), and `flags` (plain-English caveats shown in the KPI log). Use the standard financial keys (`rev`, `gm`, `oi`, `om`, `capex`, `capexpct`, `fcf`, `fcfm`, `cfo`) so the Metrics dropdown files them under Financials; everything else is a Driver.

Before building, observe one real `kpi_data` response in this session (required for any page that calls a connector); the page parses the returned row array (`PERIOD_START_DATE`, `PERIOD_END_DATE`, `REPORTED_VALUE`, `CONSENSUS_VALUE`).

## Step 4 - Build and publish

```bash
# new page
python <skill-dir>/scripts/build_artifact.py /mnt/user-data/outputs/opcomps.html work/<group>.json
# add or update a tab on the existing page: read it first (Artifact action "read" with its url)
python <skill-dir>/scripts/build_artifact.py /mnt/user-data/outputs/opcomps.html --from-page <read path>/index.html work/<group>.json
```

The script validates every row against the series map and syntax-checks the page. Then publish with the Artifact tool:
- `capabilities: {"mcp": {"servers": [{"server": "SRS MCP", "tools": ["va_company_data"]}]}}`, favicon 📊.
- New page: no `url`. Adding a group or rebuilding: pass the existing page's `url` so Bobby keeps one page with tabs. Small UI fixes afterwards: Artifact action `edit`.
- Tell Bobby that the first open asks him to allow SRS MCP and the first load takes about a minute.

## The page (what the template produces - keep it this way)

- **Metric-first blocks.** Section heading (e.g. "DRAM revenue — $mm") → one row per company → Absolute, then y/y, then q/q sub-blocks, never interleaved. q/q is quarterly only. Margin/% blocks show y/y and q/q as **pp**.
- **Sub-headings** read "DRAM revenue · y/y" / "· q/q": bold, slightly smaller than the section heading, indented with an accent tick, so it is clear they belong to the section.
- **Frozen panes like Excel:** the period header row and the A/E status row are frozen at the top; the first column (company names and section/sub-heading titles) is frozen on the left; a **horizontal scroll bar sits at the top** of the chart (pinned while scrolling), synced with the table's own.
- **Columns:** company · VA KPI used (toggleable; shows KPI name, ⚑ note, CCY→USD) · quarters · spacer · CY years.
- **Calendarized:** each fiscal quarter goes to the calendar quarter containing its midpoint (MU Aug-Nov → 4Q). CY = sum of four calendar quarters (ratios = summed numerator / summed denominator; ASP and cost per bit = average); blank unless all four exist.
- **Values:** reported wins; consensus only where unreported (grey italic). `$mm` one decimal, `%` one decimal, growth `+0.0%` / `+0.0pp` green/red, `n/m` on a zero or negative base. Bit shipments show as reported with K/M/B.
- **Rows:** `Group total` on additive $ blocks only (blank unless every shown peer has the quarter); `Peer median` on growth and %-blocks; `<highlighted> vs median` only when a company is highlighted.
- **Controls:** peer-group tabs · **Companies** dropdown (checkbox per peer, All, Only highlighted; can't untick the last) · **Metrics** dropdown (checkbox per block grouped Drivers / Financials, All, Drivers only, Financials only; can't untick the last) · **Highlight** (default None; shades and bolds that company in every section, adds vs-median rows and its callout) · Start quarter · Quarters shown (8/12/16/20) · y/y, q/q, KPI column toggles · Refresh from Visible Alpha. Companies excluded drop out everywhere: chart, totals, medians, callouts and KPI log; metrics excluded drop out of the chart and KPI log.
- **Callouts on top** (computed live, respecting the company filter): who's winning (revenue y/y ranking in the latest calendar quarter every shown peer has reported, with median); highlighted company vs peers (only when one is highlighted, incl. next-4-quarter consensus spread); widest margin spreads; data flags (failed or empty series, y/y > +200%).
- **KPI log** at the bottom: block × peer → VA KPI name (kpi_id), ⚑ notes, FX conversion, live status, then the group's `flags`.
- **Failure states** branch on connector error codes (reconnect, add connector, page permissions, approval) instead of one generic error; a failed series blanks only its rows.
- Light and dark themes; mobile-safe.

## Step 5 - Deliver (chat)

Short, callout-first: link card, then 3-4 lines covering any mapping changes vs the last run, NOT FOUND series, flags (segment stand-ins, spin double counts, pure-play proxies, dropped valuation), and that numbers were checked only if you actually spot-checked live cells. Don't restate the table.

## Rules that don't bend

- Visible Alpha only, via `va_company_data`. No hand-written SQL, no other sources, no values from memory. Blank beats wrong.
- Never choose a target/highlight company for Bobby; default None.
- Never embed VA values in the published page.
- Major metric-set changes to an existing group → tell Bobby what changed in the KPI log flags.

## Legacy: Excel comp sheet (only when Bobby asks for Excel)

Pull each series with `kpi_data(period_type="QTR", min_year=start-2, max_year=end+1)` into `work/raw/<TICKER>__<block>.json`, write `work/config.json` ("Excel config" in `references/config_schema.md`), then run `scripts/build_opcomps.py work/config.json /mnt/user-data/outputs/<Sector>_OpComps_<date>.xlsx` and `/mnt/skills/public/xlsx/scripts/recalc.py` (must report 0 errors), read `/mnt/skills/public/xlsx/SKILL.md` first, spot-check 2-3 cells, and `present_files`. The same mapping rules (Step 2) apply.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
