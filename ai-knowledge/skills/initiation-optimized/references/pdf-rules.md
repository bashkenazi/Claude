# PDF Output Rules

Load only when Bobby asks for a PDF, with `report-template.md` and the pdf skill. The PDF is built from the same
filled `<ticker>_report.py` as the Tech Daily tabs.

## Build

1. `OUTPUT_PATH` defaults to `initiation_<TICKER>.pdf` in the run folder; change it only if Bobby names a place.
2. Needs `reportlab`, and `matplotlib` for the price chart (`pip install matplotlib` if missing; with no chart data
   the cover shows a placeholder note instead).
3. Run `python <ticker>_report.py`. It refuses to build while template placeholder text remains and names the
   fields; fill them or set them empty.
4. If ReportLab raises an error, fix only the data value causing it. Do not rewrite helpers, styles or `build()`.
5. Render one page to an image and look at it before sending.

## Layout (built into the template)

- Header: Ticker | Company | Date | "INITIATION — CONFIDENTIAL". Footer: Page X of Y | Research prepared by Claude.
- Cover: navy header block (name, price, market cap, rating) → thesis (2-3 paragraphs) → annotated 2-year weekly
  price chart → key financial summary (years as columns, metrics as rows, valuation rows under a divider). No
  sell-side consensus table, no rating/PT strip.
- Contents page, then a page break before each major section.
- Tables for financials, comps, KPI history, management, guidance history, debate timeline, datapoints, expert
  calls; bullets for takeaways, risks, key questions; prose for analysis, thesis and the bull/bear synthesis.
- Every table cell is a Paragraph (`P()`, `Pb()`, `Pc()`, `Pr()`); header text prints white on navy.
- Estimated year columns are shaded light yellow via `FIN_EST_COLS` (full-row index, col 0 = metric label).
- The most recent unactualised guidance row is light red via `GUIDANCE_LRED_ROW` (1-based).
- The subject company is the first row of `COMP_TABLE_DATA` and is highlighted.
- Gross Margin and EBITDA Margin are separate rows in `FIN_DATA`.
- Chart: FactSet weekly prices, ~104 points; events annotated (beats green, misses red, warnings amber, upgrades,
  guidance); consensus PT as a dashed line.
- Bold the key takeaway at the start of each section; flag confidence (H/M/L) on forward-looking calls.
