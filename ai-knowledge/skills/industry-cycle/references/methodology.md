# Methodology (read every run)

## Calendarization
- A period end on day 1–7 of a month is treated as the prior month (52/53-week calendars; Seagate's FYE can land on Jul 1–3).
- Annual: FYE month Jan–May → label = prior calendar year; Jun–Dec → same year (Kioxia FY3/26 = 2025; Seagate FY6/26 = 2026).
- Quarterly: the calendar quarter containing the adjusted quarter-end month (Micron quarter ending Aug = 3Q).
- June/August FYE reporters lead calendar reporters by ~6/~4 months, so the latest annual column is partial.
- Check: FactSet COGS = sales − gross profit within 3% for every overlapping period.

## Inclusion
- Industry aggregates use only included vendors (flag 1) that report sales in the period, so membership can change (exits, IPOs, spins).
- Carve-outs: exclude a vendor while its reported numbers mix in another industry (e.g. WDC FY2016–FY2024 included SanDisk flash → excluded from HDD; WDC FY2025+/1Q25+ is HDD-only). Grey/dashed in the outputs.
- Consolidated multi-industry vendors (Samsung) are memo only. Vendors in two industries' economics (Micron and SK hynix hold NAND) sit in their main industry and appear as memo in the other.
- A pure-play industry may have gaps (NAND annual 2016–2017, quarterly 4Q16–1Q19); leave them blank.

## Metrics
| Metric | Definition | Aggregate |
|---|---|---|
| Revenue growth | y/y; quarterly vs same quarter last year | like-for-like: vendors included in both periods |
| Gross / EBIT / FCF margin | FF_GROSS_INC, FF_EBIT_OPER, FF_FREE_CF ÷ FF_SALES | Σ ÷ Σ |
| Capex / sales | FF_CAPEX_FIX (gross, before incentives) ÷ sales | Σ ÷ Σ |
| Capex / D&A | capex ÷ FF_DEP_EXP_CF; above 1x = growing the asset base | Σ ÷ Σ |
| Pre-tax ROIC | EBIT (LTM for quarters) ÷ avg(IC now, IC one year earlier); IC = FF_SHLDRS_EQ + FF_DEBT − FF_CASH_ST. Both IC points required; IC ≤ 0 → excluded | Σ EBIT ÷ Σ avg IC over vendors with positive avg IC |
| 3-yr incremental ROIC | (EBIT_t − EBIT_t−3) ÷ (IC_t−1 − IC_t−4), annual, shown only when IC grew; display clipped ±200% | industry sums |
| Inventory days | FF_INVEN ÷ FF_COGS × 365 (annual) or × 91.25 (quarterly) | Σ inv ÷ Σ COGS |
| Net cash / sales | (FF_CASH_ST − FF_DEBT) ÷ LTM sales | Σ ÷ Σ |
| Customer prepayments / sales | (FF_DFD_INC_CURR + FF_DFD_INC) ÷ LTM sales, plus filing-sourced deposits/LTA balances | Σ ÷ Σ over vendors with data |
| Capital returns | (FF_STK_PURCH_CF + FF_DIV_CF) ÷ FCF (FCF > 0 only); share count change y/y (FF_COM_SHS_OUT) | Σ ÷ Σ; median share change |

## Cycle position
- Percentile of the latest **full-coverage** quarter within the industry's quarterly history since 4Q16 (annual percentile since 2006 shown too). Full coverage = vendor count for that metric ≥ the max of the previous 4 quarters; otherwise the quarter is "partial" and shown separately.
- Valuation percentiles use the monthly aggregate since the start of the valuation tab (Nov-2011 for HDD/DRAM/NAND).

## Turning points
- Zig-zag on annual industry gross margin, confirmed after a 5-point reversal (`turn_threshold` in config). The final leg is "peak (open)" or "trough (open)". Quarterly zig-zag since 4Q16 for recent detail.
- At each turn: EBIT margin, ROIC, capex/sales, FCF margin, growth, and the industry's average P/B and P/E NTM over that calendar year.

## Valuation
- P/B = market cap ÷ latest reported common equity (point-in-time, known from the release date). P/E NTM = price ÷ (w·FY1 + (1−w)·FY2), w = fraction of FY1 remaining; NTM+1 = months 13–24.
- Industry = market-cap weighted: Σ mcap ÷ Σ book, Σ mcap ÷ Σ forward earnings (loss-makers lower aggregate earnings rather than dropping out); NM when aggregate earnings ≤ 0.
- Forward return: 12-month USD price return, weighted by starting market cap, of included vendors. Quintiles of the industry's own monthly valuation history; flag buckets with < 20 months.
- Small or negative book equity (heavy buybacks) makes P/B meaningless: say so and lead with P/E.

## Lead/lag
- corr(−Δ4 inventory days_t, Δ4 gross margin_t+k) and corr(gross margin_t, capex/sales_t+k), k = 0–8 quarters. Overlapping y/y windows overstate correlation; describe as indicative.

## Consensus implied
- FactSet consensus mean, rolling FY1–FY3, USD; industry = Σ metric ÷ Σ sales over vendors with all metrics. Compare with the best annual actual. Consensus EBIT is the Street's (mostly non-GAAP) basis; history is FactSet standardized EBIT.
