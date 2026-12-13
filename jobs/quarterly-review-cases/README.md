# Quarterly review: cases and valuation (trial: SK Hynix)

A "Cases & valuation" section at the top of each trial company's quarterly review
(Bobby Tech Daily, Stocks tab, `#stocks/<id>/mqr`).

## What it does

- **Five cases.** Analyst upside, base and downside come from the analyst's own model, re-run
  in the browser. "My base" and "my downside" start from an analyst case; Bobby edits the
  drivers (blue) by year or by quarter, and the edits are saved in the page database, keyed by quarter.
  A year edit sets the year's quarters: level drivers (margins, % of revenue, FX, repurchase price) to the value,
  growth drivers to one even q/q rate found so the year's y/y hits the number. A quarter edit re-adds into the year.
  FY26 has three reported quarters, so it changes through 4Q26.
- **One row list** drives the annual table, the quarterly table and the quarterly review, so all three match.
- **Quarterly review.** 4Q24–4Q27 and FY24–FY29 for a chosen case, plus the guidance, beat and management-comment
  lines from the analyst's Quarterly Review sheet (`qr_model/<id>`). "Download PDF" builds it one page wide
  (landscape letter, as many pages tall as needed) with jsPDF + AutoTable through the page's `downloads` capability.
  The analyst's original sheet stays below it, collapsed.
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
| `ext/<id>.ext.json` | Data the model lacks, from FactSet: share repurchases, treasury shares and shares outstanding by quarter. |
| `check_engine.js` | Checks the engine against the workbook: quarterly downside to 1e-6, and FY base/down vs the Summary sheet. |

## Data the page keeps

| Collection | Holds |
|---|---|
| `qr_cases/<id>` | My-case driver overrides, valuation settings per case, upside/downside picks |
| `qr_cases_log/<id>__<ts>` | One entry per save |

## Refresh when the analyst updates the model

1. Download the new workbook from SharePoint (read only). SK Hynix: Poojan / Companies / SK Hynix / Models / SRS Models.
2. Refresh `ext/000660_KS.ext.json` from FactSet Fundamentals (QTR: FF_STK_PURCH_CF, FF_TREAS_SHS, FF_COM_SHS_OUT; KRW m) when a new quarter is reported, then run:

```bash
python3 -I build_cases.py <model.xlsx> <out>/000660_KS.json '{"analyst":"Poojan","file":"SK HYNIX vNNN.xlsx","url":"<sharepoint url>","modified":"YYYY-MM-DD"}' ext/000660_KS.ext.json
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
- BVPS here is period-end equity / period-end shares. The model divides by average shares. Repurchases cut cash and equity by the amount spent and the share count at the model's repurchase price, so BVPS falls when that price is above book per share.
- The model has no repurchase history; 3Q26's ₩28.8tn (17.7m shares) comes from FactSet.

## Adding a company

Each company needs its own engine (a port of its model's driver logic) plus an entry in `SUP` in `page/cases.js`.

## Snowflake (SNOW), added 2026-12-13

| File | Role |
|---|---|
| `build_cases_snow.py` | Reads `SNOW n55.xlsx` (Model, Revenue, VA, Summary sheets) and writes `data/SNOW.json` plus a `.check.json`. |
| `page/snow-engine.js` | Port of the model: product revenue = NRR x product revenue a year earlier + net adds x revenue per new customer; PS and G&A y/y; GM, S&M %, R&D %, CFO margin, capex % by case; interest on average balances; $400m a quarter of buybacks. Published as `qr/snow-engine.js`. |
| `check_engine_snow.js` | Saved case (Summary!D6) vs the model every quarter; all three cases vs the Summary sheet's FY27. |
| `refresh_qr_model.py` | Re-reads a saved `qr_model/<id>` doc from a newer workbook: matches each row by label, then by values on shared reported quarters. |
| `data/SNOW.qr_model.json` | `qr_model/SNOW` as written after the 3Q27 print (version 2). |

Profile: `PROF.SNOW` in `page/cases.js` (EV/Sales, P/FCF, P/E; no P/B). `PROF.<id>.yrs` sets the year windows for a company whose fiscal calendar differs from AMD's (SNOW: FY ends January, QR 4Q25-4Q28, FY25-FY30).

Check at build (n55): base case every quarter 4Q27-4Q30 within 1.1e-8 relative of the model, balance sheet included; upside and downside FY27 revenue, EPS and FCF/share exact to the Summary sheet. The Summary sheet's scenario rows only reach FY27 and are memory cells (they keep the last value computed under each case).

```bash
python3 -I build_cases_snow.py "<SNOW nNN.xlsx>" out/SNOW.json '{"analyst":"Poojan","file":"SNOW nNN.xlsx","modified":"YYYY-MM-DD","price":265,"price_date":"YYYY-MM-DD"}'
```

```bash
node check_engine_snow.js out/SNOW.json out/SNOW.check.json
```

## Formatting standard (2026-12-13)

Shared by every company in `page/cases.js`: blue drivers in every case, fixed column widths with wrapped and clipped text, negatives in parentheses, beats in % for $ lines and points for margins, nm for meaningless growth, Consensus (VA) / Consensus y/y / Beat (A) or gap (E) rows, a QR window of 8+4 quarters and 2+3 years, and a PDF in the QR style (navy header, grey estimate columns, navy rules, blue guidance, grey comments, legend and footer). Rules and code pointers: `skill/references/format.md` (copy of the SRS skill `qr-cases-valuation`). `qr_check.js` renders the QR with its guidance doc and writes the PDF.

SNOW additions: revenue by region, RPO and cRPO bookings, headcount, product gross margin, non-GAAP less GAAP margin, net dilution; FY product GM and adj. FCF margin guides by call; six management lines from the 3Q27 call (`data/SNOW.qr_model.json`, page db `qr_model/SNOW` version 3).
