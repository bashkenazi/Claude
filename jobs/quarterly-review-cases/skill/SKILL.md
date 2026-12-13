---
name: qr-cases-valuation
description: Adds a company to the Cases and valuation section of Bobby Tech Daily (Stocks tab, company, Quarterly review) so its quarterly review has a valuation and editable assumptions. Ports the analyst's SRS Excel model into a browser engine that re-runs the analyst upside, base and downside cases plus My base and My downside, with blue driver cells Bobby can change by year or quarter, and a valuation by case (P/E, P/FCF, EV/Sales, P/B; year and multiple per case; upside and downside picks). Also refreshes an existing company when the analyst updates the model. Use when Bobby asks where the valuation is, where he can change assumptions, wants cases or scenarios or a price target range on a QR, says add a ticker to cases and valuation, or the model was updated and the cases need a refresh. Builds on the quarterly-review skill, which owns the guidance lines.
user-invocable: true
argument-hint: "[ticker] [refresh]"
---

# QR cases and valuation

A company's quarterly review in Tech Daily has two panels on Stocks, company, Quarterly review (`#stocks/<key>/mqr`):

1. **Cases & valuation.** Five cases: Analyst upside, base and downside (from the analyst's model, re-run in the browser) and My base and My downside (start as copies; Bobby edits the blue drivers). The panel has a valuation table by case, the cases side by side against consensus, and the annual and quarterly model.
2. **Quarterly review.** The model's lines for a chosen case, plus the guidance, beat and management lines from `qr_model/<ID>` (written by the quarterly-review skill), with a one-page-wide PDF download.

A static PDF or table has no valuation and no assumptions to change. When Bobby asks for a QR "like AMD's", he means this section.

## Where Bobby changes things (say this in every report)

- **Assumptions:** pick *My base* or *My downside* in the Model chips. Blue cells are drivers. Type a year and its quarters reset to an even path that hits it. Type a quarter and the year re-adds. Shift+click copies a quarter forward. Press **Save**. Edits are stored in `qr_cases/<ID>`, keyed by quarter label, so they survive model refreshes.
- **Valuation:** in "Valuation by case", each case has a method, a year and a multiple. "Upside uses" and "Downside uses" choose which cases set the headline.
- **Rows:** × hides a row, also in the PDF (stored in `qr_view/<ID>`).

## Files and where they live

| What | Where |
|---|---|
| Page code, shared by all companies | Tech Daily artifact `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`, file `qr/cases.js`. Repo copy: `jobs/quarterly-review-cases/page/cases.js` (bashkenazi/claude) |
| One engine per company | `qr/<x>-engine.js`. Done so far: hynix, amd, snow |
| One data file per company | `qr/cases/<ID>.json`, written by `build_cases_<x>.py` from the xlsx |
| Guidance lines | page db `qr_model/<ID>` (quarterly-review skill). `qr/tools/refresh_qr_model.py.txt` re-reads it from a newer workbook |
| Worked examples and tools (read with `read_file` on the Tech Daily artifact) | SNOW, SaaS with a January fiscal year: `qr/tools/build_cases_snow.py.txt`, `qr/snow-engine.js`, `qr/tools/check_engine_snow.js.txt`. AMD, a partly rolled stub quarter: `qr/tools/build_cases_amd.py.txt`, `qr/amd-engine.js`. The repo copy is `jobs/quarterly-review-cases/`. |

Read `references/runbook.md` before adding a company. It covers the model-mapping checks, the profile fields and the failure modes. Read `references/profile.md` when writing the `PROF.<ID>` block, and `references/format.md` for the formatting standard (blue drivers, wrapped text, number formats, consensus rows, PDF style), how to fix the analyst sheet's guidance lines, and the software (SaaS) row template.

## Add a company: steps

| # | Step | Done when |
|---|---|---|
| 1 | Find the latest SRS model (quarterly-review `references/models.md`; SharePoint Research/<analyst>/Companies/<T>/Models/SRS Models). Download it with Microsoft 365 `read_resource` and `?as=file`. Connector text cuts large sheets, so always read the xlsx with openpyxl, once with `data_only=True` and once with formulas. | xlsx on disk |
| 2 | Map the model (runbook §2). Find the case switch cell and every Upside/Base/Downside driver row. Read the first forecast column's formulas for the revenue build, P&L, tax, shares, cash flow, balance sheet and interest. Check the formula patterns of each up/down row across all forecast columns. | A driver list and a formula map |
| 3 | Write `build_cases_<x>.py` from the example: labels, cases, fixed, start, lag, const, hist (with driver values in history), consensus from the model's VA sheet, and a check file. | JSON builds |
| 4 | Write `page/<x>-engine.js`: `run(I, drv)` returns the forecast quarters with the model's formulas, in model order. | — |
| 5 | Write `check_engine_<x>.js` and run it. The saved case must match the model every forecast quarter to 1e-6 relative. Check the other cases against the Summary sheet. | Check passes; record the worst gap |
| 6 | Add `SUP.<ID>` and `PROF.<ID>` to `cases.js` (`references/profile.md`). Choose valuation methods for the business type (runbook §5). | — |
| 7 | Render headless with `scripts/render_check.js` (also at `qr/tools/render_check.js.txt`): no page errors, a valuation row for each case, the editable driver list, and one edit that moves the target. | Script output clean |
| 8 | If `qr_model/<ID>` predates the latest print, refresh it with `qr/tools/refresh_qr_model.py.txt` (save it as .py). Then fix it to the format standard (`references/format.md`): relabel and refile guidance blocks, hide rows that repeat the page, shorten text to 45 characters, add FY guides by call and one comment row per topic from the latest call as `manual_rows`. | Guidance lines current and readable |
| 8b | Run `scripts/qr_check.js` with the doc as `qr_model.json`: columns are 8+4 quarters and 2+3 years, no rows taller than ~60px, no errors. Rasterize PDF page 1 and look at it. | Screen and PDF match the standard |
| 9 | Publish with `publish_files` in patch mode: `qr/cases.js`, `qr/<x>-engine.js`, `qr/cases/<ID>.json`. Write `qr_model/<ID>` with `db_write_files` (set, ifVersion). Commit the job files to the repo branch. | Live |

**Refresh only** (analyst updated the model): run steps 1, 3 and 5 with the existing builder, publish only `qr/cases/<ID>.json`, and refresh `qr_model/<ID>`. If the check fails, the analyst changed the model's logic: diff the formulas (step 2) and fix the engine.

## Cost

| Run | Tokens |
|---|---|
| New company | 150k to 250k. The engine port is most of it. |
| Refresh | About 20k |
| Format fixes and added rows on a live company | 30k to 60k |

Keep tool output small. Print formula patterns, not whole sheets.

## Report back (template)

```
<Company> cases and valuation are live: Tech Daily, Stocks, <T>, Quarterly review, Cases & valuation.
- Check: saved <case> case matches <file> every quarter <q0>-<qN> (worst gap <x>); upside/downside vs Summary <result>.
- Valuation defaults: base <method> <x>x <FY>, downside <method> <x>x <FY>: these are placeholders, set yours in the valuation table.
- Change assumptions: My base / My downside, blue cells (list the drivers), Save.
- Guidance lines: qr_model/<T> refreshed from <file> | not refreshed (why).
- Gaps: <model lines the engine cannot reproduce, stale Summary cells, consensus caveats>.
```
