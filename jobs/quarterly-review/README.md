# Quarterly review (model-based PDF)

A 2-3 page landscape quarterly review per company in the layout of the AMD review: our numbers from the
analyst's Excel model vs Visible Alpha consensus, the guidance grid (quarter low/high/midpoint, beat, FY
guide on each call and its latest value in the FY column), demand KPIs, margins, EPS, cash and dilution,
and management commentary from the latest call.

| File | Role |
|---|---|
| `parse_sheet.py` | Parses one sheet of a workbook as returned by the Microsoft 365 connector (`read_resource`, one sheet per page) into rows + stored (unrounded) values |
| `qr_lib.py` | Company-agnostic helpers: period-keyed series from model rows and VA pulls, y/y, q/q, column layout |
| `render.py` + `render_pdf.js` | Company-agnostic renderer: config JSON -> HTML -> PDF (Node Playwright) |
| `build_<ticker>.py` | Company mapping: which model rows, VA KPIs and call items go on which line |
| `data/<TICKER>/` | Inputs: `qtr_review.json`, `model.json` (parsed model tabs), `va.json`, `transcript.json`, `meta.json` (price line) |
| `output/` | PDFs |

Run:
```bash
python3 build_snow.py data/SNOW data/SNOW/config.json
python3 render.py data/SNOW/config.json output/SNOW_Quarterly_Review_YYYY-MM-DD.pdf
```

SNOW notes (2026-12-12): model `SNOW n55.xlsx` (Poojan, saved 2026-12-03). The connector returns the Model
tab only to row 192, so diluted-share estimates are derived (PF net income / PF EPS) and SBC comes from VA.
VA capacity / on-demand product revenue is broken (capacity repeats total product revenue; on-demand stops
2Q FY26) and is left out. VA has no investments line, so net cash is not shown.
