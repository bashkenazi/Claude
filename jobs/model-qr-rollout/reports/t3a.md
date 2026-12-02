# t3a model QR batch: report (2-Dec-26)
All 22 saved to Bobby Tech Daily (https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc), collection qr_model, version 1 (all new docs). No PDFs.

| Ticker | Model file (analyst, saved) | Last reported | Rows | Note |
|---|---|---|---|---|
| 5274_TT | Aspeed v29.xlsx (Poojan, 2026-09-02) | 3Q26 (rolled) | 48 | Newer than Bobby/Ashish v26. Rolled from 3Q26 interim report (rev, GP, op inc, diluted EPS). No guidance given. VA EPS only (no VA revenue series) |
| 6669_TT | Wiwynn_v29.xlsx (Poojan, n/a) | 3Q26 | 51 | v29 is newer than v28 in index. Ties filing (diluted EPS NT$38.99; VA EPS is basic NT$41.46). No guidance |
| 6981_JT | Murata v1.xlsx (Rebecca, n/a) | 2Q27 (rolled) | 52 | Claude-template tab (fix_hdr.py); 516 rows cut so only the product-revenue block reads. Capacitors/Inductors rolled to 2Q27; total revenue filed; FY Mar-27 forecast raise filed; duplicate guidance-block rows hidden |
| 8046_TT | Nan Ya PCB v31.xlsx (Bobby/Ashish, n/a) | 3Q26 (rolled) | 58 | Newest model is in Bobby/Ashish/Companies/Nan Ya PBC (v31), not the v8 in Nanya Tech. Rolled from 3Q26 interim report; application mix and qualitative outlook filed |
| ADBE | ADBE v75.xlsx (Rebecca, 2026-09-11) | 3Q26 | 127 | Ties VA. Model already carries BP&C / CMP lines. Q4/FY26 guide filed; old FX memo rows hidden; annual header fixed (fix_fy.py) |
| ADSK | ADSK v36.xlsx (Poojan, n/a) | 3Q27 | 50 | Newer than v35. Ties VA. 253 rows cut (wide tab): no opex beyond G&A, EBIT, EPS or cash flow in the read. Revenue label shortened (fix_lbl.py). FY27 guide filed |
| AKAM | AKAM v66.xlsx (Poojan, 2026-11-23) | 3Q26 | 162 | Ties VA. Q4/FY26 guide incl. capex filed. 31 rows cut |
| CDW | CDW_v36.xlsx (Poojan, n/a) | 3Q26 (rolled) | 66 | Rolled revenue ($6,754.5M) and EPS ($3.26) to 3Q26. Labels shortened (fix_lbl.py). Q4/FY26 outlook filed. 226 rows cut |
| CFLT | CFLT v32.xlsx (Poojan, n/a) | 4Q25 | 171 | Newer than v31. Model final: IBM merger approved by holders 12-Feb-26; no reporting since; no VA coverage. Revenue label shortened |
| Chroma | Chroma ATE _v1.xlsx (Bobby/Ashish, n/a) | 2Q25 | 87 | Model not rolled for five quarters. Latest print (3Q26) and outlook filed as text. 96 rows cut. Doc id "Chroma" |
| CRM | CRM v83.xlsx (Poojan, n/a) | 2Q27 | 116 | Newer than v82. Header rebuilt (fix_crm.py: year/month rows to 1Q27A/FY27E); revenue label shortened; revenue sits in Segments section. Ties VA. Q3/FY27 guide and Braze deal filed. 138 rows cut. Q3 print due this week |
| DOCU | DOCU v66.xlsx (Poojan, 2026-10-19) | 2Q27 | 143 | Ties VA. Q3/FY27 guide filed. Q3 print due this week |
| DT | DT v78.xlsx (Poojan, 2026-11-03) | 2Q27 | 180 | Ties VA. Arize; Q3/FY27 guide filed. 14 rows cut |
| DXC | DXCv66.xlsx (Poojan, n/a) | 2Q27 | 142 | Newer than v64. Ties VA revenue; VA has no EPS series. FY27 guide cut filed. 113 rows cut |
| ESTC | ESTC v71.xlsx (Poojan, n/a) | 2Q27 | 143 | Newer than v70. Ties VA. New revenue disclosure from 1Q FY28 noted; Q3/FY27 guide filed |
| FIG | FIG v14.xlsx (Rebecca, 2026-09-21) | 3Q26 (rolled) | 71 | Rolled rev, GP, op inc, EPS, FCF from 4-Nov-26 call. Q4/FY26 guide filed. Title row missing in the tab (set in doc). 30 rows cut |
| GLOB | GLOB v25.xlsx (Rebecca, n/a) | 3Q26 | 104 | Ties VA. Q4/FY26 guide, AI Pods run rate filed. 81 rows cut |
| VRSN | VRSN_v11.xlsx (Rebecca, n/a) | 3Q26 | 46 | Ties call (rev $443M). FY26 guide and KPIs filed. No VA coverage in the view. 67 rows cut |
| NTNX | NTNX v56.xlsx (Poojan, n/a) | 1Q27 | 137 | Ties VA (rev $772.4M, EPS $0.73). Q2/FY27 guide filed |
| PATH | PATH_v44.xlsx (Poojan, n/a) | 2Q27 | 129 | Ties VA. EBIT label shortened. Q3/FY27 guide filed. Q3 print due this week |
| PAYC | PAYC v76.xlsx (Poojan, n/a) | 3Q26 | 90 | Ties VA. FY26 raise filed |
| SOUN | SOUN_v15.xlsx (Poojan, n/a) | 3Q26 | 127 | Ties VA revenue; VA has no EPS series. LivePerson, FY26/FY27 guide filed |

Fresh VA revenue and EPS consensus (one Snowflake query on SRS_VENDORS.FUNDAMENTALS.VISIBLE_ALPHA_KPIS_V) added under revenue and EPS for 20 tickers; models' own VA rows kept. Gaps in the view: VRSN and CFLT (no rows), Aspeed revenue, DXC and SOUN EPS. Filings check (latest call or interim report) in filings.md.
Read fixes (header/label text only, no data): fix_hdr.py (Murata, from qr_t2b), fix_crm.py, fix_fy.py (ADBE), fix_lbl.py (ADSK, CDW, CFLT, PATH, CRM).

## Standard lines each model lacks (for the analyst)
- 5274_TT: segment/product split; customers; revenue guidance only in model (company gives none).
- 6669_TT: revenue guidance rows (none given); customers (hyperscaler concentration).
- 6981_JT: total revenue, gross profit, operating income, EPS, cash flow (tab cut / template holds product revenue only); remaining product segments; customers.
- 8046_TT: guidance rows (none given); ABF/BT split no longer disclosed (application mix only); customers.
- ADBE: customers; KPI block thin (AI-first ARR).
- ADSK: everything below G&A in the read (EBIT, EPS, cash flow) because the tab is too wide; customers.
- AKAM: customers; capex block (capex guide filed as text only).
- CDW: revenue guidance rows (company guides GP/EPS growth only); segment block by end-market (commercial/government/education); customers.
- CFLT: none to add (company acquired; model final).
- Chroma: everything after 2Q25 (model needs rolling); guidance rows.
- CRM: Revenue & guidance section (revenue sits under segments); customers; new Agentforce revenue lines.
- DOCU: customers (>$300K ACV kept); ARR line.
- DT: customers.
- DXC: revenue guidance low/high rows (organic growth guide only); customers.
- ESTC: new sales-led / self-serve split (from 1Q FY28); customers.
- FIG: revenue guidance low/high rows; customers (NDR, >$10K/$100K counts).
- GLOB: customers (top clients kept); AI Pods line.
- VRSN: VA consensus (not in view); domain-base KPI rows; quarterly guidance (none given).
- NTNX: revenue guidance low/high rows; customers.
- PATH: revenue guidance low/high rows; customers.
- PAYC: revenue guidance rows (FY only); customers.
- SOUN: revenue guidance rows; EPS consensus not in VA view.

## Failures
None. All 22 saved.
