---
name: va-financials
description: "Fetch Visible Alpha financial metrics for any public company — reported actuals, consensus estimates, and beat/miss analysis by reporting period."
argument-hint:
  "company": "Apple or AAPL"
  "kpi": "revenue"
  "period_type": "DEFAULT, QTR, FY, or HY"
user-invocable: true
---

# Skill: VA Financials

Two resolution calls, then one audited data pull. Phases 1 and 2 each return a `display_message`
field — **echo it verbatim** to the user, no paraphrasing or extra prose, then take the action
described in `next_action`.

## Phase 1 — Resolve company

Call `va_company_data(action="resolve", company="<user input>")`.

The response is `{status, display_message, selection? | candidates?, next_action, rows}`. Branch on `status`:

- `single_match` — echo `display_message` (which reads `"resolved to ticker <X> with company id <Y>"`), then proceed to Phase 2 with `selection.va_company_id`.
- `multiple_matches` — echo `display_message` (the numbered list), wait for the user's pick `N`, then proceed to Phase 2 with `candidates[N-1].va_company_id`.
- `no_match` — echo `display_message` and stop.
- `error` — echo `display_message` and stop.

## Phase 2 — Resolve KPI

Call `va_company_data(action="list_kpis", va_company_id=<from Phase 1>, search=[<user_keyword>])`.

- `search`: pass the user's bare keyword as a single-element array (e.g. `["revenue"]`). **Do NOT semantically expand** the keyword — the server does ILIKE-ANY matching. Omit `search` entirely when the user did not name a KPI; the server falls back to common KPIs only.
- `common_only`: omit by default. Pass `common_only=false` only when the user explicitly asks to browse beyond headline KPIs ("show me all of Apple's KPIs"). Useful in combination with a `search` keyword to widen long-tail matches.
- `period_type`: omit (defaults to `"DEFAULT"`) unless the user named a cadence — `"QTR"`, `"FY"`, or `"HY"`.

Branch on `status` exactly as in Phase 1:

- `single_match` — echo `display_message` (`"resolved to <kpi_name> with kpi id <K> for ticker <ticker>"`), proceed to Phase 3 with `selection.kpi_id`.
- `multiple_matches` — echo `display_message`, wait for user's pick `N`, proceed to Phase 3 with `candidates[N-1].kpi_id`.
- `no_match` — echo `display_message` and stop (suggest the user retry with a different keyword or no keyword).
- `error` — echo `display_message` and stop.

**Before invoking Phase 3** — echo the `fetching_message` field verbatim (`"fetching <va_ticker> <kpi_name> ..."`) so the user sees a progress indicator while the data is pulled. Source by status:
- `single_match` → `selection.fetching_message`
- `multiple_matches` → `candidates[N-1].fetching_message` (after the user's pick)

## Phase 3 — Fetch the data

Call the audited server-side action:

```
va_company_data(action="kpi_data",
  va_company_id=<from Phase 1>,
  kpi_id=<from Phase 2>,
  period_type="DEFAULT")
```

- `va_company_id` and `kpi_id` are **required**. Pass `"DEFAULT"` for `period_type` unless the
  user named a cadence in Phase 2, in which case carry that value forward (`"QTR"`, `"FY"`, or
  `"HY"`).
- `min_year` / `max_year` are **optional**, inclusive period-year bounds — pass them only when
  the user asked for a specific window ("last 3 years", "since 2022", "FY22 through FY24").
  Omitting both returns full history (every period VA has for that KPI), which is fine for a
  single-KPI ask but can blow past context on a multi-KPI panel — narrow with these two params
  in that case rather than fetching everything and trimming client-side.
- Never hand-write the SQL and never call `snowflake(action="query")` for this — the action runs
  a fixed, audited server-side query. Only `va_company_id`, `kpi_id`, `period_type`, `min_year`,
  and `max_year` change.

The action returns one row per reporting period with `period`, `year`, `period_start_date`,
`period_end_date`, `reported_value`, `consensus_value`, `number_of_broker`, `unit_symbol`,
`reported_yy`, `consensus_yy`, and `beat_miss_pct` (plus the ticker / KPI name identifiers).
Rows come back ordered oldest → newest.

- Empty result set — say the KPI has no data for that company and cadence, and stop.
- `{"error": ...}` — report the error verbatim and stop.

## Phase 4 — Present the rows

Answer the user's actual question from the rows, then show a compact markdown table of the
periods. Keep it to the columns that carry the answer — typically period, reported,
consensus, beat/miss %, and YoY.

- Report every figure **exactly** as the action returned it. Never round, rescale, or
  reconstruct a number from memory, and never show a value the action didn't return.
- Label units from `unit_symbol`. `reported_yy` / `consensus_yy` / `beat_miss_pct` are
  fractions (`0.0432` = +4.32%) — render them as percentages.
- When `unit_symbol` is `%`, the action already reports `reported_yy` / `consensus_yy` as the
  level rather than a YoY change — don't relabel them as growth.
- Bold the load-bearing numbers. Lead with the answer, not the table.
- A NULL `consensus_value` means no broker coverage for that period — show it as blank, not zero.

**Graph it as well as tabling it, where a picture earns its place.** Multiple periods of a
series is a trend, and a trend reads better as a chart than as rows:

- Several periods returned → render a chart of the series alongside the table (line for a level
  or growth trend over time, bars for period-over-period comparison, reported vs consensus as
  two series when both are populated). One or two periods → table only.
- The chart must be built **only** from the rows the action returned — same values, same units,
  same periods. Never extend, smooth, or interpolate a series to make the shape nicer, and skip
  periods with a NULL rather than plotting them as zero.
- Label the axis with `unit_symbol`, and keep the table underneath — the chart is the shape, the
  table is the record.

## Optional: publish to Notion / Slack

There is no dashboard URL on this path — publish the written answer, not an embed.

- Notion: use the native Notion MCP `notion-create-pages` with your summary + table.
- Slack channel ID: `slack_send_message(channel_id=<id>, text=<summary>)` — the **native**
  Slack MCP tool, not `slack_upload_file` (that one is for file bytes).
- Vague reference ("post to my page" / "share to a channel"): use the `publish-to-notion` or
  `publish-to-slack` skill for search + disambiguation.
- Before posting ensure that the message is human readable and concise.

## Strict rules

- Every composite tool call must include `action` as the first argument.
- Echo each step's `display_message` verbatim in Phases 1 and 2. Do **not** rewrite,
  summarize, expand, or add commentary on those.
- Do not construct SQL by hand — `va_company_data(action="kpi_data")` owns the query.
- Do not fabricate a dashboard link or download link — this path returns rows only, and any
  chart you render must come from those rows (see Phase 4).
