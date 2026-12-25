# FactSet pull recipe

Call `FactSet_Metrics` once per run before any Fundamentals call (the tool requires it), with all codes below in one batch, `data_products=["fundamentals"]`. Use one `request_id` (uuid4) for every FactSet call in the run.

## Fundamentals (USD, `audit: AUDIT_CARD`, `data_type: fundamentals`)
The response limit is hit by ~3 metrics × 10 ids × 22 years. Batch **2–3 metrics per call, all ids**. Results land in `/mnt/user-data/tool_results/*.json`; pass those to `factset_tidy.py` with an idmap (`{"STX-US": "STX", ...}`).

Annual (`periodicity: ANN`, `fiscalPeriodStart: 2005-01-01`, `fiscalPeriodEnd: today`):
1. FF_INVEN, FF_COGS
2. FF_DEP_EXP_CF, FF_SHLDRS_EQ
3. FF_DEBT, FF_CASH_ST
4. FF_COM_SHS_OUT, FF_STK_PURCH_CF
5. FF_DIV_CF, FF_DFD_INC_CURR, FF_DFD_INC

Quarterly (`periodicity: QTR`, start = 5 quarters before the first displayed quarter, e.g. 2015-07-01 for 4Q16):
1. FF_INVEN, FF_COGS
2. FF_SHLDRS_EQ, FF_DEBT, FF_CASH_ST
3. FF_DEP_EXP_CF, FF_DFD_INC_CURR, FF_DFD_INC

Core series when there is no workbook (same batching, annual + quarterly): FF_SALES, FF_GROSS_INC · FF_EBIT_OPER, FF_CAPEX_FIX · FF_OPER_CF, FF_FREE_CF. Store as SALES, GP, EBIT, CAPEX, CFO, FCF (rename keys in core.json) and build include flags from the config (1 where the vendor reports and no carve-out applies).

Identifiers that work: tickers with region suffix (`STX-US`, `000660-KR`, `2408-TW`, `285A-JP`, `005930-KR`); delisted names resolve by ticker or CUSIP (`6665-JP` Elpida; `80004C101` legacy SanDisk, since `SNDK-US` now points to the 2025 spin).

## Estimates (`consensus_rolling`, `currency: USD`, `periodicity: ANN`, `relativeFiscalStart: 1`, `relativeFiscalEnd: 3`)
One metric per call: SALES, INC_GROSS, EBIT, CAPEX. These return inline (small); save `mean` per id with `fiscalYear` and `fiscalEndDate`.

## Valuation (new peer sets)
Monthly month-end: `FactSet_GlobalPrices` split-adjusted close (local and USD) and shares; FF_COM_EQ quarterly, applied from its report date; FY1/FY2/FY3 EPS from `consensus_rolling` with `startDate`/`endDate` and `frequency: AM`. Build P/B, P/E NTM and NTM+1 as in `methodology.md`, in the same layout as the HDD/DRAM/NAND workbook's Valuation Data tab, so `import_workbook.py` reads it.
