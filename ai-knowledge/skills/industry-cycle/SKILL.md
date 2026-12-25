---
name: industry-cycle
description: "Industry cycle analysis for Bobby Ashkenazi (SRS). For any peer set grouped into industries (HDD vs DRAM vs NAND, optical, semicap, substrates, MLCCs), pulls 20 years of FactSet fundamentals, monthly valuation and FY1-FY3 consensus and answers where each industry is in its cycle: margins, growth, capex intensity and capex/D&A, FCF, ROIC and incremental ROIC, inventory days, net cash, capital returns, customer prepayments, peaks and troughs with valuation at each turn, forward returns by valuation quintile, lead/lag and consensus-implied margins vs prior peaks. Outputs a live-formula workbook, a dashboard artifact and a Notion page under Anthropic Output. Use when Bobby says 'run industry cycle', 'cycle analysis for [industry]', 'where are we in the [memory/HDD/optical] cycle', 'refresh the HDD DRAM NAND analysis', 'is this a peak', or uploads an industry margins workbook to update, extend or visualize. Not for peer KPI comps (operating-comps) or estimate revisions (consensus-revisions)."
user-invocable: true
argument-hint: "[industry set or peer group]"
---

# Industry Cycle

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Answers one question for a group of industries: **where is each one in its cycle, is supply responding, and is the market pricing it like a peak?** History is the evidence; the output says what is different this time and who benefits or loses.

Runs end to end in one turn. The only stop is Step 2 when the peer set or include rules are new (no saved config).

## Token tally

Start a running estimate when the skill loads. Count tool results and file reads at characters ÷ 4 for prose, ÷ 3 for tables, JSON and number-dense output; count your own output the same way. Report it as `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)` in the Notion footer, the dashboard footer (`meta.json` → `footer`) and as the last line of the chat reply. Always label it "est.".

## Fixed references

| What | Where |
|---|---|
| Companies DB (only universe source) | Notion data source `collection://dafc595f-4910-83ae-854b-87195fe454aa` (Company, Ticker, Sector, Tier). Query with `notion-query-multiple-data-sources`, pairing it with `collection://094c595f-4910-8365-8067-87cc8550c3a0`; page with OFFSET 100 |
| Feedback page | OpenClaw Agent Feedback `576c595f491082d689e581151461103e` |
| Output parent | Anthropic Output `2d0c595f4910838a82bf0110e2694937` |
| Saved peer-set configs | `references/configs/<slug>/` (config.json, names.json, idmap.json). `hdd-dram-nand` is the first |
| Method and rules | `references/methodology.md` (read every run) |
| FactSet pull recipe | `references/factset-pull.md` (exact metric codes, batching that fits the response limit) |
| Scripts | `scripts/factset_tidy.py`, `import_workbook.py`, `build_cycle.py`, `extend_workbook.py`, `render_dashboard.py` |
| Dashboard template | `assets/dashboard_template.html` |
| Recalc | `/mnt/skills/public/xlsx/scripts/recalc.py` (read the xlsx skill before touching the workbook) |

**Tools, loaded in one `tool_search` batch at the start:** `mcp__FactSet__FactSet_Metrics`, `FactSet_Fundamentals`, `FactSet_EstimatesConsensus`, `FactSet_GlobalPrices`, `mcp__Notion__notion-fetch`, `notion-create-pages`, `notion-query-multiple-data-sources`, `mcp__SRS_MCP__srs_documents`.

**Why FactSet, not Visible Alpha:** the org default for hard figures is the SRS sources (Visible Alpha), but this analysis needs 20 years of history, delisted vendors (Elpida, legacy SanDisk), point-in-time book value and monthly rolling consensus. Visible Alpha has none of those reachably. Say this in the Inputs section. Use `srs_documents` only for what FactSet lacks (Step 4).

**Not used:** the Datapoint Filter and the Supabase auto-load. This skill produces numeric time series, not evidence entries, so there are no rows to admit or load. If Bobby asks to stage callouts as datapoints, hand them to the `datapoint-filter` skill rather than writing rows here.

## Precedence

Bobby in the current conversation → this skill's dated Named Overrides (below) → the feedback toggles → this file. Feedback toggles govern layout, formatting and retrieval; they cannot change the calculation rules in `methodology.md`. If a toggle would, report the conflict in Inputs and keep the method until Bobby makes it a named override.

## Named overrides

_None yet. Add dated entries here, e.g. "2026-11-02 — use 4-point turn threshold for HDD"._

## Workflow

### Step 1 — Read feedback (once)

Fetch the feedback page. It is large: save it and grep. Read **Global Feedback to be read by every agent** (date format YYYY-MM-DD, readability: bold numbers and thesis-critical phrases, impact dots 🟢🟢/🟢/none/🔴/🔴🔴, sourcing: list all inputs) and the skill toggle **Industry Cycle Feedback** if it exists. Rules dated after this file override it. If the skill toggle is missing, say so in Inputs.

### Step 2 — Peer set and include rules

- **Saved config matches the request** (e.g. "refresh HDD DRAM NAND"): load `references/configs/<slug>/` and continue.
- **Workbook uploaded in this layout:** run `import_workbook.py` (it reads core series, include flags and the valuation tab). Its include flags are the rules.
- **New industry set:** resolve names from the Companies DB (Sector field) and propose `industries`, `memo`, and any carve-outs (spin-offs, acquisitions, segments that should be excluded before a date, consolidated vendors to show as memo). This is the one stop: show the proposed groups and rules in a short list, wait for Bobby, then save the config under `references/configs/<slug>/` in the working copy and tell him to repackage. Default rules from `methodology.md` § Inclusion.

### Step 3 — Pull FactSet

Follow `references/factset-pull.md`. In short: `FactSet_Metrics` first (mandatory), then Fundamentals in batches of 2–3 metrics × all ids, annual from 2005 and quarterly from 3Q15, USD, `audit: AUDIT_CARD`. Large results are saved to `/mnt/user-data/tool_results/`; pass those paths straight to `factset_tidy.py`. Consensus: `consensus_rolling`, FY1–FY3, USD, one call per metric (SALES, INC_GROSS, EBIT, CAPEX); save means to `cons_<METRIC>.json` as `{id: [[fy, end, mean] ×3]}`. For a new peer set with no workbook, also pull FF_SALES, FF_GROSS_INC, FF_EBIT_OPER, FF_CAPEX_FIX, FF_OPER_CF, FF_FREE_CF and monthly prices, shares, common equity and FY1–FY3 EPS (see the recipe) to build the core and valuation series.

Verify calendarization: COGS should equal sales − gross profit within 3% for every overlapping period. Any mismatch means a fiscal-calendar problem; fix before continuing.

### Step 4 — Fill what FactSet lacks

- **Customer prepayments / deposits / LTA balances.** FactSet deferred income is patchy. For each vendor with no value in the last 4 quarters, run one `srs_documents` call over its latest 10-K/10-Q (`document_type=["filing"]`) asking for customer prepayments, deposits and long-term-agreement balances. Add found balances to the series as `[filing]`-sourced and list them in Inputs.
- **Industry unit data** (bits, ASPs, exabytes, $/TB, wafer starts). Only if Bobby asks or the config lists a source; FactSet does not carry it. Never fill from memory.

### Step 5 — Build

```
python scripts/build_cycle.py --config config.json --core core.json --ext ext.json --cons-dir . --out analysis.json
```
Then write `callouts.json` yourself (see Step 6) and `meta.json` (subtitle naming the vendors per industry, method bullets copied from `methodology.md`, inputs list, footer with the tally).

```
python scripts/render_dashboard.py --analysis analysis.json --callouts callouts.json --meta meta.json \
  --template assets/dashboard_template.html --out /mnt/user-data/outputs/industry-cycle-<slug>.html
python scripts/extend_workbook.py --workbook <in.xlsx> --ext ext.json --analysis analysis.json --names names.json \
  --out /mnt/user-data/outputs/<name>.xlsx --asof YYYY-MM-DD
python /mnt/skills/public/xlsx/scripts/recalc.py /mnt/user-data/outputs/<name>.xlsx 180
```
**Checks before publishing:** recalc reports zero errors; the workbook's industry ROIC, inventory days, capex/D&A, net cash and prepayment rows match `analysis.json` on a sample of periods (a mismatch means the formula and the engine disagree on a rule: fix the engine or the formula, never the number). Run `python scripts/check_render.py <page.html>` (Playwright, chart library stubbed because the sandbox cannot reach cdnjs): every tab displays and there are no page errors.

### Step 6 — Write the synthesis

`callouts.json` holds the only prose. Every number in it must appear in `analysis.json`. Structure, per Bobby's scaffolding and investment philosophy (what is changing, magnitude, who benefits, who loses):
- `read`: 3–5 sentences. Where each industry sits, whether supply is responding, how valuation and consensus compare with prior peaks.
- `positive` / `negative`: 2–4 each, impact dots, bold figures and the thesis-critical phrase.
- `inflections`: what has turned or is turning (inventory, capex/D&A, prepayments, consensus direction).
- `caveats`: coverage gaps (partial latest quarter, missing vendors), distortions (tiny book equity → P/B, JV capex), small samples (quintiles with < 20 months).

Name vendors as winners and losers where the data supports it (e.g. lowest capex/D&A in a capacity race, highest prepayment cover).

### Step 7 — Publish

1. **Dashboard:** `Artifact` publish the HTML (favicon 💽 or one fitting the set). On a refresh of a set that already has a page, pass its `url` so the link stays the same.
2. **Workbook:** `present_files` on the .xlsx.
3. **Notion:** `notion-create-pages` under Anthropic Output, title `Industry Cycle — <set> — YYYY-MM-DD`. Sections as `## … {toggle="true"}` with tab-indented sub-toggles (Formatting rule): **Callouts** (positive, negative, inflections), **Key Themes** (what's changing, who benefits, who loses, quantified), **Cycle position** (table: metric × industry, latest and percentile), **Peaks and troughs**, **Consensus vs prior peak**, **Links** (dashboard URL, workbook name), **Inputs** (every source read, anything that failed, rule conflicts, the FactSet-vs-VA note), footer tally.

### Step 8 — Chat reply

Links to the dashboard and Notion page, the workbook card, 4–6 bullets (the most important callouts), any data gaps, then the tally line. No tables in chat.

## Rules

- Never fill a missing value from memory or another vendor. A gap shows as "–" and is listed in caveats.
- Latest periods are usually partial. Cycle position uses the latest quarter with full vendor coverage; the partial quarter is shown separately and labelled.
- Report margins and ratios exactly as computed; percentiles are within the industry's own history, never across industries.
- Dates YYYY-MM-DD everywhere.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
