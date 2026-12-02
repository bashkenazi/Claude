# t2c model QR batch: report (2-Dec-26)
All 24 saved to Bobby Tech Daily (https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc), collection qr_model, version 1 (new docs). No PDFs. rows_cut = 0 for every ticker.

| Ticker | Model file (analyst, saved) | Last reported | Rows | Note |
|---|---|---|---|---|
| LITE | LITE v49.xlsx (Rebecca, 2026-11-16) | 1Q27 | 137 | Ties VA. Q2 guide filed; model 2Q27E $1,737M is above the $1.575-1.625B guide. Marvell-Lumentum combination noted |
| MDB | MDB v74.xlsx (Poojan, 2026-11-20) | 3Q27 (rolled) | 129 | Rolled from 1-Dec release (model flagged 1Q27/2Q27 as E though values equal reported). Q4/FY27 guide filed |
| MKSI | MKSI_v8.xlsx (Bobby/Ashish, n/a) | 3Q26 | 69 | Ties VA. Q4 guide filed; model 4Q26E EPS $4.35 below the $5.00 +/-0.38 guide |
| MPWR | MPWR v42.xlsx (Poojan, 2026-10-30) | 3Q26 | 107 | Ties VA. Q4 guide filed |
| MRVL | MRVL v73.xlsx (Rebecca, n/a) | 3Q27 (rolled) | 181 | Rolled from 1-Dec release (now 2 end markets: DC $2,650M; Comms & other $505M). Q4 guide filed; 4Q27E below $3.9B guide |
| MTSI | MTSI v29.xlsx (Bobby/Ashish, n/a) | 3Q24 | 52 | Model not rolled for nine quarters (QR data ends Jun-24). Latest print (4Q FY26) and 1Q FY27 guide filed as text |
| 2408_TT | Nanya Tech v35.xlsx (Bobby/Ashish, n/a) | 3Q26 | 50 | Ties VA. Qualitative outlook filed (no numeric guide). VA has no EPS series |
| NET | NET_v50.xlsx (Poojan, n/a) | 3Q26 | 148 | Ties VA. Q4/FY guide filed; model 4Q26E rev $786.6M well below $845-846M guide |
| 3110_JT | Nitto Boseki_v5.xlsx (Poojan, n/a) | 2Q27 | 63 | Ties VA. FY forecast raise filed |
| NOW | NOW v120.xlsx (Poojan, n/a) | 3Q26 | 103 | Ties VA. Stray template header labels blanked in the read (fix_now.py). Q4/FY guide filed |
| NTAP | NTAP v111.xlsx (Poojan, n/a) | 2Q27 (rolled) | 158 | Newer than v109 in index. Rolled from 1-Dec release; FY27 raise filed; 3Q27E $1,798M far below $2.25-2.40B guide |
| NXPI | NXPI v95.xlsx (Bobby/Ashish, n/a) | 3Q26 | 122 | Newer than v94. Ties VA. Q4 guide filed; 4Q26E below guide. VA has no EPS series |
| ON | ON v48.xlsx (Bobby/Ashish, n/a) | 3Q26 | 125 | Ties VA. Q4 guide, Synaptics/Ferric filed. VA has no EPS series |
| ONTO | ONTO_v35.xlsx (Poojan, n/a) | 3Q26 | 78 | Ties VA. Q4 guide filed; 4Q26E below guide |
| ORCL | ORCL v57.xlsx (Poojan, 2026-09-11) | 1Q27 | 155 | Ties VA rev (EPS $1.92 vs VA $1.95). Q2/FY27 guide and Investor Day targets filed; Q2 print 14-Dec |
| P | P v25.xlsx (Rebecca, n/a) | 3Q27 | 74 | Ties VA (company now Everpure). Q4/FY27 raise filed. QR tab has no EPS or cash-flow block |
| PANW | PANW n56.xlsx (Poojan, 2026-11-19) | 1Q27 | 119 | Ties VA. Q2/FY27 guide filed |
| PLTR | PLTR_v48.xlsx (Poojan, 2026-11-03) | 3Q26 | 146 | Ties VA. Q4/FY26 guide filed |
| QCOM | QCOM v145.xlsx (Bobby/Ashish, 2026-11-27) | 4Q26 | 119 | Model revenue is non-GAAP ($10,442M; GAAP/VA $10,322M, $120M settlement). Q1 FY27 guide filed. VA has no EPS series |
| RBRK | RBRK_v22.xlsx (Rebecca, n/a) | 3Q27 | 85 | Model already rolled for 30-Nov print (ties). Header typos fixed (fix_seq.py). Q4/FY27 guide filed |
| RMBS | RMBS_v26.xlsx (Poojan, 2026-10-27) | 3Q26 | 71 | Ties VA. Q4 guide filed |
| 005930_KS | Samsung v102.xlsx (Bobby/Ashish, 2026-10-29) | 3Q26 | 153 | Ties VA (KRW bn). Q4/2027 outlook filed |
| SANM | SANM Claude model_v2.xlsx (Bobby/Ashish, n/a) | 4Q26 (rolled) | 92 | Claude-template tab (fix_hdr.py; guidance-block rows hidden). Rolled to 4Q FY26 (rev, op inc, EPS only; no segment split disclosed). Q1/FY27 guide filed. Fresh VA not added (model carries consensus; VA 3Q26 stale) |
| 009150_KS | SEMCO v1.xlsx (Rebecca, n/a) | 3Q26 (rolled) | 121 | Claude-template tab with segment revenue only. Rolled to 3Q26 (segments); total revenue and 3Q26 OP filed; VA revenue consensus added |

Fresh VA revenue and EPS consensus (one Snowflake query on VISIBLE_ALPHA_KPIS_V) added under revenue and EPS for every ticker except SANM; models' own VA rows kept. Filings check (latest release or call) in filings.md.

## Standard lines each model lacks (for the analyst)
- LITE: customer section; KPIs.
- MDB: customer section (NRR, >$100K customers).
- MKSI: segment block (Semiconductor / E&P / Specialty Industrial); customers.
- MPWR: customers; KPIs.
- MRVL: revenue guidance low/high rows; customers (custom XPU customers); model still splits comms sub-lines the company no longer reports.
- MTSI: everything after 3Q FY24 (model needs rolling); end-market segments; guidance rows.
- 2408_TT: guidance rows (company gives none); EPS consensus not in VA; customers.
- NET: customers (large customers, DBNRR).
- 3110_JT: segment block (Electronic Materials etc.); guidance rows.
- NOW: revenue guidance low/high rows (subscription guide only as text); customers.
- NTAP: customers; estimates need updating to the new guide.
- NXPI: customers; KPIs; EPS consensus not in VA view.
- ON: customers; EPS consensus not in VA view.
- ONTO: customers; KPIs; estimates below guide.
- ORCL: revenue guidance low/high rows; customers; KPIs.
- P: EPS block; cash-flow block; customers.
- PANW: customers; KPIs.
- PLTR: customers.
- QCOM: customers; EPS consensus not in VA view.
- RBRK: segment block; customers; KPIs.
- RMBS: segment block (product / royalties / contract); customers.
- 005930_KS: revenue guidance rows (none given); customers.
- SANM: segment values after ZT (not disclosed); cash-flow block; gross margin for 4Q26 (non-GAAP GM not disclosed); customers.
- 009150_KS: total revenue, gross profit, operating income, EPS and cash flow (tab has segment revenue only); customers.

## Failures
None. All 24 saved.
