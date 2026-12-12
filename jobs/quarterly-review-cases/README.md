# Quarterly review: cases and valuation (trial: SK Hynix)

A "Cases & valuation" section at the top of each trial company's quarterly review
(Bobby Tech Daily, Stocks tab, `#stocks/<id>/mqr`).

## What it does

- **Four cases.** Analyst base and analyst downside come from the analyst's own model, re-run
  in the browser. "My base" and "my downside" start from an analyst case; Bobby edits the
  quarterly drivers, and the edits are saved in the page database.
- **Dynamic valuation for every case.** Choose P/E, P/FCF, EV/Sales or P/B (total book,
  tangible book, or tangible book excluding net cash), a year from FY27 to FY29, and a multiple.
  Choose which case sets the upside and which sets the downside.
- **Standard rows.** Capex and capex as % of sales; a book value breakdown (cash, debt, net cash,
  PP&E, intangibles, working capital, other); ROE; a forecast out to FY29; consensus and the
  variance to consensus.

## Files

| File | Role |
|---|---|
| `build_cases.py` | Reads the analyst workbook (xlsx) and writes the page data JSON: drivers for each case, history, consensus and Summary-sheet figures. |
| `page/hynix-engine.js` | A port of the SK Hynix model (revenue build, P&L, cash flow, PP&E, balance sheet). Published as `qr/hynix-engine.js`. |
| `page/cases.js` | The page section. Published as `qr/cases.js` and loaded at the end of `index.html`. |
| `check_engine.js` | Checks the engine against the workbook: quarterly downside to 1e-6, and FY base/down vs the Summary sheet. |

## Data the page keeps

| Collection | Holds |
|---|---|
| `qr_cases/<id>` | My-case driver overrides, valuation settings per case, upside/downside picks |
| `qr_cases_log/<id>__<ts>` | One entry per save |

## Refresh when the analyst updates the model

1. Download the new workbook from SharePoint (read only). SK Hynix: Poojan / Companies / SK Hynix / Models / SRS Models.
2. Run:

```bash
python3 -I build_cases.py <model.xlsx> <out>/000660_KS.json '{"analyst":"Poojan","file":"SK HYNIX vNNN.xlsx","url":"<sharepoint url>","modified":"YYYY-MM-DD"}'
```

```bash
node check_engine.js <out>/000660_KS.json
```

3. The downside must match exactly. Base drift of up to ~1% vs the Summary sheet is expected: the Summary keeps the base from the last time the model was switched to base.
4. Publish `<out>/000660_KS.json` as `qr/cases/000660_KS.json` (patch mode). Saved "my" cases keep their overrides, keyed by quarter.

## Known model notes (SK Hynix v107)

- The model was saved on the downside case (Summary!U5 = 3).
- The capex split by PP&E class uses gross PP&E in the first forecast quarter and accumulated depreciation afterwards. The engine copies this so the numbers tie.
- The Summary "EBITDA" rows equal operating profit for FY26–FY28.
- The Summary FY26 EPS excludes FX gains, so it is 3.4% above P&L EPS.
- BVPS here is year-end equity / year-end shares. The model divides by average shares.

## Adding a company

Each company needs its own engine (a port of its model's driver logic) plus an entry in `SUP` in `page/cases.js`.
