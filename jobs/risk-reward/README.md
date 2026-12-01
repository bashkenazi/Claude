# Risk / reward (Tech Daily › Stocks)

Back-of-the-envelope bear / base / bull for every Tier 1–3 name, on the Bobby Tech Daily artifact:
- **Stocks › company › Risk / reward**: one stock, every input editable, saved for everyone in `rr_edit/<TICKER>`.
- **Stocks › Risk / reward · Tier 1–3** (`#stocks/~rr`): all names, sortable by expected return, up/down ratio, multiple percentile.

## How the numbers are built
| Piece | Source |
|---|---|
| Fiscal-year drivers (revenue, EPS, EBITDA, FCF, net debt) | Visible Alpha consensus (reported where the year is done) from Snowflake `SRS_VENDORS.FUNDAMENTALS.VISIBLE_ALPHA_KPIS_V`, saved in db doc `rr/universe` |
| Price, market value (→ shares), net debt when VA has none | FactSet, live in the page (`FactSet_GlobalPrices`, `FactSet_EstimatesConsensus` NET_DEBT) |
| Bear / bull driver | Base × FactSet broker low ÷ mean and high ÷ mean for the same fiscal year (clamped 0.4–1.0x and 1.0–2.5x; ±15% when FactSet has no range) |
| Bear / base / bull multiple | 25th / median / 75th percentile of the stock's 5-year monthly NTM multiple (FactSet point-in-time NTM consensus and month-end prices; EV multiples use today's shares and net debt). No history: today's multiple ±25% |
| Probabilities | 25 / 50 / 25 |
| Target year | First fiscal year ending 9+ months from today (about 12 months out) |

**Primary method (★)**, the obvious one for the business: EV/EBITDA for GPU rental, DC infra / bitcoin miners, IPPs, power generation and nuclear; software uses P/E when mature (growth under 12%) or on 35x or less, P/FCF for growth software with a 15%+ FCF margin, otherwise P/E up to 60x and EV/sales above that; EV/sales or EV/EBITDA when EPS is negative or P/E is over 80x; EV/sales for space; P/E for everything else (semis, hardware, internet, IT services). All four methods are always shown side by side.

Snowflake prices (`VISIBLE_ALPHA_DAILY_MARKET_DATA_V`) are not readable by the `MCP_ANALYST` role (no grant on the S&P share), so prices come from FactSet.

## Refresh the drivers
1. Run `drivers.sql` through the SRS MCP `snowflake` tool, replacing `__IDS__` with ~70 VA company ids at a time from `data/va_ids.txt`; save each result as `data/drv<N>.json`.
2. Names whose EPS or revenue line has a company-specific name are in `data/va_supplement.txt`; refresh them with the wider query in the git history of this README if their values change.
3. `python3 build_universe.py <page data.json>` → `data/rr_universe.json`.
4. Write it with `ArtifactData set` (collection `rr`, doc `universe`, `if_version` = current version).

`page/rr.js` is the published page module (`rr.js` next to the artifact page); `test_model.js` runs the model in Node against stubbed FactSet data.
