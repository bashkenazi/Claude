# cases.js: the SUP entry and the PROF block

## SUP (top of cases.js)

```js
SNOW: { file: 'qr/cases/SNOW.json', engine: 'qr/snow-engine.js', eng: () => window.__qcEngines && window.__qcEngines.SNOW, fs: 'SNOW-US', name: 'Snowflake' }
```
`fs` is the FactSet id for the live price. The key must match the Stocks-tab company key (`idOf` upper-cases it and drops ` US Equity`).

## PROF.<ID> fields

| Field | Meaning |
|---|---|
| `unit`, `cur`, `big`, `ps`, `shM`, `psd` | Unit label, currency symbol, large unit for valuation (`['$','bn']`), per-share scale, share multiplier, decimals for per-share values |
| `valYears` | Years offered in the valuation table |
| `yrs` | Year windows: `sb` (cases side by side), `vs` (vs consensus columns), `ann` (annual model table), `qm` (first quarter in the model's quarterly table). The QR window is automatic (8 reported + 4 estimate quarters, 2 reported + 3 estimate years); set `qr: [first, last]` and `qrFy: [...]` together only to override it. Omit `yrs` for AMD's calendar. |
| `growthNote` | One line shown under the model, on how the growth drivers work |
| `DRV` | Editable drivers: `t` is `pct` or `num`; `lv` is the row field it sets; `g: 1` means a year edit solves an even growth rate so the year's y/y hits the number; `flow: 1` means a year value is split across quarters |
| `FIXED` | Drivers that are the same in every analyst case but editable in my cases (read from `I.fixed`) |
| `ROWS` | One list drives the annual table, the quarterly table and the QR. `{ g: 'Section' }` starts a section. A row is `{ l, v, u, ed?, edOn?, cons?, c? }`: `v` uses `F(k)`, `YY(k)` or `QQ(k)`; `u` is `bn` ($m: 1 dp below 100), `p` (%), `pt` (a level in points, such as a margin gap), `ps` (per share), `m1` (1 dp) or `n` (count); `YY`/`QQ` return `'nm'` for a negative base or a change beyond ±200%; `ed` names the driver; `cons` names the consensus key; `c` is `tot` or `sub` |
| `SB` | Cases-side-by-side lines: `[label, r => value, consKey, consScale, decimals or 'p']` |
| `hideDefault`, `noPB`, `dropQrCons` | Sections and qr_model lines hidden by default; `noPB` drops P/B where book value does not matter; `dropQrCons: /^consensus/i` drops the analyst sheet's consensus level rows, which repeat the page's own (keep its beat rows: they hold pre-print history) |
| `hist(r)`, `post(q, D, i)` | Per-row hooks for history and forecast rows |
| `derive(r)` | Ratios from levels (margins, % of revenue, EPS, FCF/share). Runs on quarters and on fiscal-year rows. |
| `FLOWS`, `STOCKS` | Fields summed into a year, and fields taken from the year's fourth quarter |
| `agg(r, qs)` | Year values that are neither sums nor year-end values (average q/q rates, repurchase price) |
| `place(t)` | Which section a qr_model guidance or comment line goes under (regex on its label) |
| `src(I)`, `pdfFoot` | Source note under the panel, and the PDF footer |

## Row checklist for a new company

- Every driver in `DRV` has one row with `ed`, and that row's value in a forecast quarter equals the driver. For example, the y/y row of a line driven y/y on the same quarter a year earlier.
- Every driver row also shows history: the builder puts driver values in `hist`.
- Consensus keys exist in `cons_q` and `cons_fy` under the same name.
- Lines the business is judged on come first. For SaaS: product revenue, NRR, customers, RPO, billings, margins, adjusted FCF, FCF less SBC, net cash. Leave book value out where it does not matter.
