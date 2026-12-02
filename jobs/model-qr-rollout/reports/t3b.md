# t3b model QR batch: report (2-Dec-26)
21 of 22 saved to Bobby Tech Daily (https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc), collection qr_model, version 1 (all new docs). TOST failed. No PDFs.
Every QR tab was checked against its title (all match the named company). VA consensus: one Snowflake query on SRS_VENDORS.FUNDAMENTALS.VISIBLE_ALPHA_KPIS_V (rev + EPS), cons/<T>.json via va_build.py, merged only where the model lacks a consensus row (cons_merge.py). Model revenue and EPS tie to VA reported for every ticker at the model's last quarter. Filings: one srs_documents_analyze pass per ticker (filings.md); next-quarter / FY guide and the latest print's KPIs filed as text rows.

| Ticker | Model file (analyst, saved) | Last reported | Rows | Note |
|---|---|---|---|---|
| TDC | TDC v87.xlsx (Poojan, n/a) | 3Q26 (rolled) | 95 | Model stopped at 2Q26; rolled from 5-Nov release (rev 399, recurring 359, EPS 0.70, ARR 1,512). FY26 EPS raised to $2.86-2.90. VA rev + EPS added. Old D&A geography rows hidden. 4 rows cut |
| TEAM | TEAM v85.xlsx (Poojan, n/a) | 1Q27 | 171 | Ties VA. Q2 guide $1,825-1,835M; FY27 raised (~13.75%). VA EPS added. 92 rows cut |
| TTAN | TTAN  v20.xlsx (Poojan, n/a) | 2Q27 | 111 | Ties VA. Q3 guide $285-287M filed. VA rev + EPS added. Q3 FY27 print due early Dec. 19 rows cut |
| SNPS | SNPS v51.xlsx (Bobby/Ashish, n/a) | 3Q26 | 126 | Total revenue label fixed (fix_lbl.py). Old IP & System Integration and Software Integrity rows hidden (now DA / Design IP). FY26 raised. 43 rows cut |
| FTNT | FTNT v57.xlsx (Poojan, n/a) | 3Q26 | 144 | Ties VA. Q4/FY26 guide filed (FY raised). 163 rows cut. Sujay copy (v64, 2025) not used |
| GDDY | GDDY v64.xlsx (Poojan, n/a) | 3Q26 | 107 | Total revenue label fixed. Old Domains / Bus. Apps / Hosting rows hidden. No numeric Q4 guide; FY26 toward high end of $5.215-5.255B. Investor Night 1-Dec not reviewed |
| GLBE | GLBE_v40.xlsx (Poojan, n/a) | 3Q26 | 137 | Ties VA. Non-GAAP now ex acquisition costs (Passport). Q4/FY guide filed (FY raised). VA EPS added |
| GTLB | GTLB n38.xlsx (Poojan, n/a) | 3Q27 (rolled) | 124 | Rolled from 1-Dec release (rev 293.6, op inc 43.4, EPS 0.24). Q4/FY27 guide filed (raised). VA not yet updated for 3Q27. 25 rows cut |
| GWRE | GWRE v74.xlsx (Poojan, n/a) | 4Q26 | 165 | Ties VA. FY27 guide filed; hyperexponential acquisition (~$1.7B + $0.4B earn-out) noted. Q1 FY27 print due early Dec |
| IT | IT_v13.xlsx (Poojan, n/a) | 3Q26 (rolled) | 62 | Model stopped at 2Q26; rolled from 3-Nov release (rev 1,504.8, EPS 3.59). FY guide raised but ranges not in release. VA rev + EPS added. Zero R&D/G&A rows hidden. 126 rows cut |
| KVYO | KVYO v39.xlsx (Poojan, n/a) | 3Q26 | 78 | Ties VA. Q4/FY guide filed. 88 rows cut |
| MNDY | MNDY_v33.xlsx (Poojan, n/a) | 3Q26 | 144 | Ties VA. New AI ARR KPI; adj FCF ex restructuring. Q4/FY guide filed. VA has no EPS series |
| NTSK | NTSK_v9.xlsx (Poojan, n/a) | 2Q27 | 128 | Ties VA. Q3/FY27 guide filed. VA rev + EPS added. 19 rows cut |
| OKTA | OKTA v74.xlsx (Poojan, n/a) | 3Q27 (rolled) | 142 | Rolled from 1-Dec release (rev 834, op inc 223, EPS 1.04). Q4/FY27 guide filed. VA not yet updated for 3Q27 |
| PCOR | PCOR v46.xlsx (Poojan, n/a) | 3Q26 | 69 | Ties VA. DroneDeploy deal; Q4/FY guide filed (raised). VA EPS added. 143 rows cut |
| QLYS | QLYS_v28.xlsx (Poojan, n/a) | 3Q26 | 63 | Ties VA. Q4/FY guide filed (raised). 90 rows cut |
| S | S v41.xlsx (Poojan, n/a) | 2Q27 | 81 | Ties VA. Q3/FY27 guide filed. Read has no op-income block (121 rows cut). Q3 FY27 print due early Dec |
| SAP | SAP n42.xlsx (Poojan, n/a) | 3Q26 | 81 | Ties VA (EUR m). FY26 outlook filed. Read has no op profit / EPS / cash-flow block (183 rows cut). VA has no EPS series |
| VRNS | VRNS_v24.xlsx (Poojan, n/a) | 3Q26 | 72 | Ties VA. Proofpoint acquisition at $49.75/sh (vote 22-Dec); no guidance. VA EPS added. 133 rows cut |
| WDAY | WDAY v101.xlsx (Poojan, n/a) | 3Q27 | 138 | Ties VA. Q4/FY27 guide and FY28 framework filed. 15 rows cut |
| WIX | WIX v65.xlsx (Poojan, n/a) | 3Q26 (rolled) | 127 | Model stopped at 2Q26; rolled from 10-Nov release (rev 570.2, EPS 1.42). FCF margin guide cut to ~16%. VA EPS added |

## Standard lines each model lacks (not calculated or filed)
- TDC: quarterly revenue guide rows (company guides growth % only, filed as text); VA GM and EBIT margin; capex.
- TEAM: capex.
- TTAN: VA GM and EBIT margin; capex.
- SNPS: capex.
- FTNT: capex (FY guide filed as text).
- GDDY: capex; no VA EPS series in VA.
- GLBE: VA GM; capex.
- GTLB: capex.
- GWRE: capex.
- IT: quarterly revenue guide rows (company gives none); VA GM and EBIT margin; segments (Insights / Conferences / Consulting not in QR tab); capex.
- KVYO: capex.
- MNDY: capex; no VA EPS series.
- NTSK: VA GM and EBIT margin; capex.
- OKTA: capex.
- PCOR: segments; capex.
- QLYS: segments; capex.
- S: operating income block (in cut rows); segments; capex.
- SAP: quarterly guide rows (company gives none); operating profit, EPS and cash-flow blocks (in cut rows); capex; no VA EPS series.
- VRNS: cash-flow block; segments; capex.
- WDAY: quarterly total-revenue guide rows (company guides subscription only, filed as text); VA EBIT margin; capex.
- WIX: VA GM and EBIT margin; capex.

## Failures
- TOST (Bowen/Companies/TOST/Models/SRS Models, TOST v15.xlsx): read_resource timed out 3 more times today (v15 sheet list, v15 sheet 5, v14 sheet 5); 7 timeouts in total. Not read, not saved.
