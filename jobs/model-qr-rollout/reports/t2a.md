# Model quarterly review: Tier 2 batch t2a (2026-12-02)

Saved to Bobby Tech Daily (https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc), collection qr_model: 23 new docs (v1; 2454_TT, 6857_JT and AIXA re-saved as v2 after fixing beat lines). No PDF. Rows = visible rows. VA = fresh Visible Alpha revenue/EPS lines added (Snowflake VA tables, pulled 2-Dec-26); otherwise the model's own VA rows were kept.

| ticker | model file (analyst, saved) | last reported | rows | note |
|---|---|---|---|---|
| 2313 TT (Compeq) | Compeq_v5.xlsx (Bobby/Ashish, n/a; in Compeq/Models, not SRS Models where v3 sits) | 3Q26 | 99 | No Quartr or VA coverage, so no filings check or consensus. Model VA rows all #NotAvailable, hidden. Segment and customer $ are SRS estimates. rows_cut 72 |
| 2454 TT (Mediatek) | Mediatek v28.xlsx (Poojan, 2026-07-31) | 3Q26 (rolled) | 95 | Not rolled: rolled from the 3Q26 deck. Platform $ from reported mix. 4Q26 guide NT$210.1-221.8bn; model 4Q26E 207.5bn is below the low end. Admin exp moved from Segments to Opex. VA rev/EPS added. FY26 column is pre-print |
| 3017 TT (Asia Vital) | Asia Vital_v22.xlsx (Rebecca, 2026-11-27) | 3Q26 | 44 | Ties. Server mix (65%) and outlook filed (capex NT$15bn/17bn). No numeric guide. VA rev/EPS added. rows_cut 41 |
| 6857 JT (Advantest) | Advantest_v2.xlsx (Rebecca, 2026-08-12) | 2Q27 (rolled) | 121 | **Advantest_v3.xlsx is an HP Inc model saved under the Advantest name**, so v2 used. Rolled from the 2Q27 deck. FY27 guide raised to ¥1,863bn (OP ¥967bn); model estimates stale (FY27E ¥1,535bn). VA rev/EPS added. rows_cut 36 |
| Accton (2345 TT) | Accton_v12.xlsx (Poojan, n/a) | 3Q26 | 88 | Ties (EPS 23.27 vs 23.39 reported). No numeric guide; outlook note. Model VA kept. rows_cut 29 |
| ACN | ACN v64.xlsx (Rebecca, n/a) | 4Q26 | 81 | Ties to Q4 FY26. FY27 guide note. Bookings filed (consulting row moved to KPIs). No segment estimates in model. rows_cut 75 |
| ADI | ADI_v67.xlsx (Poojan, n/a) | 4Q26 | 67 | Ties. Revenue block moved from Segments to Revenue & guidance. **From Q1 FY27 Data Center becomes its own end market** (wireless to Industrial; recast due Feb-27). VA EPS added. rows_cut 38 |
| AIXA | AIXA_v5.xlsx (Rebecca, n/a) | 3Q26 (rolled) | 105 | Not rolled: rolled from the Q3 release. FY26 guide confirmed. EPS row moved from Commentary. VA EPS added. rows_cut 30 |
| ALAB | ALAB v25.xlsx (Rebecca, n/a) | 3Q26 | 76 | Ties. Estimates stale: 4Q26E $420M vs guide $730-750M. GP and EBIT moved out of revenue/opex blocks. EPS guide and VA EPS added. rows_cut 113 |
| Alchip (3661 TT) | Alchips v24.xlsx (Poojan, n/a) | 3Q26 (rolled) | 41 | Not rolled: rolled from the 3Q26 deck (US$ converted at implied NT$31.80). HPC row moved from Cash flow to Segments. Model VA kept. rows_cut 125 |
| AMAT | AMAT v76.xlsx (Bobby/Ashish, n/a) | 4Q26 | 148 | Ties. Q1 FY27 guide already in model. Model 1Q27E Display + Other ($783M) vs ~$400M 'Other' guide flagged. rows_cut 17 |
| AMKR | AMKR_v6.xlsx (Poojan, n/a) | 3Q26 | 107 | Ties. 4Q guide in model. Model VA kept. rows_cut 88 |
| ANET | ANET_v88.xlsm (Rebecca, n/a) | 3Q26 | 147 | Ties. FY27 guide (+38-40%, AI ~$7B, campus ~$2B) filed. rows_cut 0 |
| APH | APH_v16.xlsx (Rebecca, n/a) | 3Q26 | 55 | Ties. **2:1 split 3-Sep-26**: model EPS guide rows are pre-split, beat hidden, split-adjusted guide filed. 3Q26 segment sales/margins filed (no segment rows in tab). VA rev/EPS added. rows_cut 151 |
| ARM | ARM_n28.xlsx (Poojan, n/a) | 2Q27 (rolled) | 47 | Not rolled: rolled from Q2 FY27 letter. License/royalty and ACV filed; RPO no longer reported. 3Q27 guide. VA rev/EPS added. rows_cut 112 |
| ASM NA | ASM_v45.xlsx (Bobby/Ashish, n/a) | 3Q26 | 90 | Ties. 2027 >€5.7bn noted. EPS moved from Commentary; placeholder rows hidden. VA EPS added. rows_cut 33 |
| ASML | ASML_v111.xlsx (Bobby/Ashish, n/a) | 3Q26 (rolled) | 153 | Not rolled: rolled from the Q3 release (EPS includes €510M equity gain). Model 4Q26E €13.99bn below the €14.2-15.2bn guide. EUV/DUV/region/bookings 3Q26 blank (not in release). rows_cut 32 |
| AVGO | AVGO v84.xlsx (Rebecca, n/a) | 3Q26 | 107 | Ties. Revenue block moved to Revenue & guidance. AI multi-year guide filed (FY26 $58B, FY27 ~$115B, FY28 $230B). Model FY26 AI row (35.9bn) stale; 4Q26E above guide. rows_cut 0 |
| BE | BE v23.xlsx (Rebecca, n/a) | 3Q26 (rolled) | 68 | **BE v26.xlsx is a Marvell model saved under the BE name**, so v23 used. Rolled from Q3 8-K. FY26 guide raised ($4.4-4.6B). Guide rows moved out of Segments. rows_cut 105 |
| BESI | BESI v54.xlsx (Bobby/Ashish, n/a) | 3Q26 | 85 | Ties. Tab flags every quarter through 4Q27 as actual; re-flagged in the read. Q4 guide note. rows_cut 34 |
| Bizlink (3665 TT) | Bizlink_v9.xlsx (Poojan, 2026-09-23) | 3Q26 (rolled) | 71 | Not rolled: rolled from 3Q26 deck (GP/OP/application $ derived from reported margins and mix). Interplex consolidated from late Sep. rows_cut 25 |
| CBRS | CBRS_v6.xlsx (Poojan, n/a) | 3Q26 | 89 | Ties GAAP $210.8M. Core-basis split (cloud $145M, hardware $86M), RPO $26.1B filed. Estimates stale: 4Q26E $279M vs $310-330M guide. rows_cut 95 |
| CDNS | CDNS_v59.xlsx (Bobby/Ashish, n/a) | 3Q26 | 132 | Ties. Period header ('26 Q3A') normalised in the read. 4Q26E $1.571B below the guide low end. rows_cut 12 |

## Standard lines each model lacks (could not be calculated or filed)
- 2313 TT: no guidance, no VA consensus (not covered), no customer disclosure from filings.
- 2454 TT: no quarterly customer data (Customer A-D rows empty), no 3Q26 FCF (capex not given).
- 3017 TT: no guidance (none given), no opex total, no EPS/margin consensus beyond VA rev/EPS.
- 6857 JT: no quarterly EPS for 2Q27 (not given), no Q3 guide (company gives 2H only), application split blank for 2Q27.
- Accton: no guidance (none given), no customer concentration.
- ACN: no segment (type of work) estimates in the model.
- ADI: no recast Data Center end-market history yet (due Feb-27).
- AIXA: no equipment/service or regional split for 3Q26 (not in release); FY26 column pre-print.
- ALAB: no customer concentration; product split is SRS estimates; forward estimates stale.
- Alchip: no opex split, CFO or FCF for 3Q26 (not disclosed); no guidance.
- AMAT: none material.
- AMKR: no customer concentration.
- ANET: customer verticals are SRS estimates; no >10% customer %.
- APH: segment history only 3Q26; no GM/opex guidance.
- ARM: license/royalty history only 2Q27; 2Q27 FCF not legible.
- ASM NA: no regional or end-market split (rows empty), no GM/OPM consensus after hiding placeholders.
- ASML: EUV/DUV, end-use, region, units and bookings for 3Q26 not in the release.
- AVGO: no RPO/cRPO after 3Q25 in model.
- BE: no non-GAAP opex split for 3Q26; model VA is older vintage.
- BESI: no € hybrid-bonding revenue disclosure (model HB lines are BofA-model estimates).
- Bizlink: no opex split, CFO, capex for 3Q26; no EPS consensus.
- CBRS: no GAAP-to-core reconciliation lines in model.
- CDNS: none material.

## Failures (not saved)
- 2382 TT (Quanta): Quanta Computer_v28.xlsx 'Qtr review' tab holds DigitalOcean (DOCN) data; the template was never switched to Quanta. No other current Quanta model (Poojan/Companies/Quanta has only Quanta v1).
- AEHR: AEHR v2.xlsx 'Quarterly Review' (sheet 8) is a Claude-template tab whose revenue, GP and EPS cells are #InvalidTicker / #VALUE! (dead data links); no usable figures.
