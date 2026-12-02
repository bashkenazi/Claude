# t2d report: Tier 2 model QRs (25 tickers), saved to Bobby Tech Daily qr_model (all new, v1)
Tech Daily: https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc (Stocks > QR · SRS model; A-Z at #stocks/~qr). No PDFs.

| Ticker | Model file (analyst, saved) | Last reported | Rows | Note |
|---|---|---|---|---|
| SHOP | SHOP v138 (Poojan, n/a) | 3Q26 | 91 | No recast; Q4 guide filed; VA EPS added (model had rev cons) |
| SITM | SITM_v18 (Poojan, n/a) | 3Q26 | 93 | Renesas TPD acquired 1-Jul: TPD $86.3M filed as segment row; combined basis from Q4; 3:1 split 7-Dec; rows_cut 24 |
| SMCI | SMCI v37 (Poojan, 2026-11-30) | 1Q27 | 77 | v37 newer than v35 in index; FY27 raised to $72-82B filed; VA EPS added; rows_cut 110 |
| SMTC | SMTC_v8 (Rebecca, n/a) | 3Q27 | 56 | Cellular modules held for sale; Q4 guide filed; rows_cut 103 |
| SNDK | SNDK_v10 (Poojan, n/a) | 1Q27 | 52 | v10 newer than v9; segments (DC/edge/consumer) filed for 1Q27; VA rev+EPS added, EPS x8 to pre-split basis; rows_cut 126 (segments, cash flow below cut) |
| SNOW | SNOW n54 (Poojan, n/a) | 2Q27 | 128 | Q3 FY27 not yet reported; Q3 and FY27 guide filed; VA EPS added |
| SOI_FP | SOI_v5 (Rebecca, n/a) | 4Q26 (H2 FY26) | 86 | HALF-YEAR model (H1 shown as 2Q, H2 as 4Q; fix_half.py). Not rolled for H1 FY27: reported H1 and FY27 guide filed; D&A life change noted |
| STM | STM v65 (Rebecca, n/a) | 3Q26 | 133 | New reportable segments from 1-Jan-27 (no recast yet); Q4/FY26 guide filed; rows_cut 45 |
| STX | STX v85 (Rebecca, n/a) | 1Q27 | 116 | Revenue label shortened (fix_lbl.py) so it reads as the revenue line; guide filed; rows_cut 80 |
| 3436_JT | SUMCO v1 (Rebecca, n/a) | 1Q26 | 221 | Claude template (fix_hdr). NOT ROLLED for 2Q/3Q26: reported quarters + Q4/FY26 forecast filed; FST deconsolidated 30-Sep; VA rev (JPY bn) added; rows_cut 394 |
| 6976_JT | Taiyo Yuden v1 (Rebecca, n/a) | 1Q27 | 257 | Claude template (fix_hdr). NOT ROLLED for 2Q FY27: reported + raised FY27 forecast filed; Integrated Modules & Devices folded into Others (old line hidden); VA rev+EPS added; model estimate EPS cells look broken ($0.06) |
| TCS | TCS v69 (Rebecca, n/a) | 2Q27 | 148 | No recast; AI rev KPI noted; no guidance; model already carries USD/INR consensus; rows_cut 79 |
| TEL | TEL_v4 (Bobby/Ashish, n/a) | 3Q26 | 54 | NOT ROLLED for 4Q FY26: reported 4Q + Q1 FY27 guide filed; rows_cut 112 (no segment rows in read) |
| TER | TER v54 (Rebecca, n/a) | 3Q26 | 87 | No recast; Q4 guide filed; rows_cut 99 |
| 8035_JT | Tokyo Electron v43 (Bobby/Ashish, n/a) | 2Q27 | 79 | JPY bn; 5:1 split; FY27 guide + WFE filed; rows_cut 166 |
| TSEM | TSEM v8 (Rebecca, 2026-11-03) | 3Q26 | 56 | SiPho KPI; Q4/FY26 guide + new LT model noted; rows_cut 119 |
| TTMI | TTMI_v8 (Bobby/Ashish, 2026-10-22) | 3Q26 | 121 | Acquisitions noted; Q4, FY26 and prelim FY27 guide filed; rows_cut 72 |
| TXN | TXN v77 (Bobby/Ashish, 2026-10-22) | 3Q26 | 136 | No recast; Q4 guide filed |
| VRT | VRT v23 (Poojan, n/a) | 3Q26 | 78 | Orders no longer disclosed; Q4 + raised FY26 guide filed; VA EPS added; rows_cut 127 |
| VST | VST_v20 (Poojan, n/a) | 2Q26 | 74 | NOT ROLLED for 3Q26: reported adj EBITDA + 2026/2027 guide filed; rows_cut 25 |
| WDC | WDC v81 (Rebecca, n/a) | 1Q27 | 67 | Segments (Cloud/Client/Consumer) filed for 1Q27; Q2 guide filed; rows_cut 70 |
| 3231_TT | Wistron_v26 (Poojan, 2026-11-17) | 3Q26 | 85 | TWD M; no guidance; rows_cut 44 |
| WOLF | WOLF_v58 (Bobby/Ashish, 2024-05-16) | 3Q24 | 57 | STALE (pre-Chapter 11, titled Cree Inc). Latest Q1 FY27 numbers in notes only; needs a new model |
| WPRO | Wipro USD v45 (Rebecca, n/a) | 2Q27 | 56 | Revenue label shortened (fix_lbl.py); IT services (guided line) sits in Segments; Q3 guide filed; VA not added (INR vs USD model); rows_cut 116 |
| ZS | ZS v83 (Poojan, 2026-11-12) | 4Q26 | 149 | NOT ROLLED for 1Q27 (VA reported rev $949.3M, EPS $1.23 filed). CrowdStrike to acquire Zscaler (~$43.9B, announced 23-Nov-26) filed |

## Standard lines each model lacks (for the analyst; some companies do not guide these)
- SHOP: GM and EPS guidance, capex, customers
- SITM: capex
- SMCI: segments, capex, customers
- SMTC: EPS guidance, capex, customers
- SNDK: GM and EBIT consensus, capex, customers (segments and cash flow below the connector cut)
- SNOW: numeric revenue guidance rows, GM and EPS guidance, capex, customers
- SOI_FP: GM and EPS guidance, capex, customers
- STM: EPS guidance, capex, customers
- STX: GM guidance, capex, customers
- 3436_JT: GM guidance, GM/EBIT/EPS consensus, EPS guidance, capex, customers (model not rolled since 1Q26)
- 6976_JT: GM guidance, GM/EBIT consensus, EPS guidance, capex, customers
- TCS: numeric revenue guidance (none given), GM guidance, EBIT consensus, EPS guidance, capex, customers
- TEL: segments (below cut), GM guidance, capex, customers
- TER: capex, customers
- 8035_JT: numeric revenue guidance rows, segments, capex, customers
- TSEM: GM and EPS guidance, capex, customers
- TTMI: GM guidance, capex, customers
- TXN: GM guidance, capex, customers
- VRT: segments, GM guidance, capex, customers
- VST: numeric guidance rows, capex, customers (EBITDA-guided utility)
- WDC: capex, customers
- 3231_TT: guidance rows (none given), capex, customers
- WOLF: everything current (stale model)
- WPRO: revenue guide sits under IT services in Segments, GM/EPS guidance, capex, customers
- ZS: labelled revenue/EBIT/EPS consensus (model's VA block is unlabelled "Total revenue"/"EPS - Diluted - Operating" rows), capex

## Failures
None. All 25 saved (qr_model v1, new documents).

## Method notes
- VA consensus: one Snowflake query on SRS_VENDORS.FUNDAMENTALS.VISIBLE_ALPHA_KPIS_V (rev + EPS), built into cons/<T>.json by va_build.py, merged by cons_merge.py only where the model lacks a consensus row (SHOP, SMCI, SNDK, SNOW, VRT EPS; SNDK, 3436_JT, 6976_JT revenue; 6976_JT EPS).
- Every QR tab was checked against its title/rows (all match the named company; WOLF's tab is titled Cree Inc, the former name).
- Filings: one srs_documents_analyze pass per ticker on the latest call/release (filings.md).
