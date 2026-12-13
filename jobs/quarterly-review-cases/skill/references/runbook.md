# Runbook: porting an SRS model into a cases engine

## 1. Read the workbook

- Download with Microsoft 365 `read_resource` on `file:///<drive>/<item>?as=file`. Copy the file into its own new folder. Open it with `python3 -I`.
- Load it twice: `openpyxl.load_workbook(p, data_only=True)` for values, and `data_only=False` for formulas.
- Sheet names can carry trailing spaces (SNOW: `'Summary '`). Use `wb.worksheets[0]` or strip names.
- Period row: find the row that holds labels like `2027 Q3` / `2027 E`. Row 6 often says Actual / Est. The first `Est.` column is the first forecast quarter.
- Fiscal labels: use `<q>Q<yy>A|E` (for example `3Q27A`). `cases.js` takes the fiscal year from characters 2 and 3, and `qr_model` periods use the same labels without the suffix.

## 2. Map the model

1. **Case switch.** Find a cell that `CHOOSE(...)` references (SNOW: `Summary!D6`; AMD: `Summary!W5`). Record which case the file was saved on. Cached values reflect that case only.
2. **Driver rows.** Search the label column for `Upside`, `Base`, `Downside` and the CHOOSE row above them. Typical drivers are revenue growth by segment, NRR / net adds, gross margin, opex % or y/y, CFO margin, capex % and working-capital days.
3. **Formula patterns.** For each driver row, normalise the formulas across every forecast column (replace this column's letter with `C` and earlier columns with `C-n`) and print the distinct patterns. If every up/down row refers only to the base row (`=C70+1%`, `=C143-30`) or holds stored values, all three cases can be read from one saved file. If an up/down row refers to the CHOOSE row or to another case-dependent line, the cached value only holds for the saved case: port that chain into the engine.
4. **First forecast column.** Print the label and formula of every non-empty row in the first forecast column, plus the next column for lag rules (y/y on `C-4`, q/q on `C-1`). This is the engine spec.
5. **Circularity.** Interest income on average cash is circular if cash depends on net income. Check how CFO is built. SNOW sets CFO as a margin on revenue, so there is no loop. If there is a loop, iterate in the engine until the change is below 1e-9.
6. **Summary sheet.** Scenario rows are often memory cells (`=IF(D6=1,V15,H40)`). They keep the value from the last time the model ran on that case, so they can be stale. Treat a gap there as information, not as an engine error, unless the saved case also fails.

## 3. Builder (`build_cases_<x>.py`)

Write the JSON keys the shared page and the engine expect. The SNOW example shows each one.

| Key | Content |
|---|---|
| `q`, `hq` | Forecast labels (13 quarters) and reported labels (about 15, so the first reported fiscal year is complete) |
| `cases.{up,base,down}.<driver>` | One value per forecast quarter |
| `fixed.<k>` | Inputs that are the same in every case (SBC by line, tax rates, days, buyback $, award shares, rates, lives) |
| `start`, `lag`, `const` | Balances at the last reported quarter, the last four quarters for y/y rules, and lines held flat |
| `hist.<field>` | Reported quarters, with the engine's field names. Also add driver values for history (y/y, q/q, ratios) so driver rows read across. |
| `cons_q_labels`, `cons_q`, `fy`, `cons_fy` | Consensus from the model's VA sheet. Its row 7 holds labels like `3Q-27` / `FY-27`. |
| `meta`, `price`, `val_default`, `flags` | Source file, FactSet price fallback, default valuation per case |
| `<out>.check.json` | Live model columns for the saved case, and the Summary scenario rows |

## 4. Engine (`page/<x>-engine.js`)

- `run(I, drv)` loops over the forecast quarters, follows the model's formula order, and returns one object per quarter. Read a driver with `(drv[k] || I.fixed[k])[i]`, so the editable fixed inputs work.
- Fields the shared page needs: `rev`, `ni`, `shares`, `eps`, `fcf`, `fcfps`, `sh_eop`, `cash` (include investments if net cash should), `debt` (or `cur_debt` + `lt_debt`), `equity`. Without `equity` there is no net cash and no EV/Sales.
- Register with `(root.__qcEngines = root.__qcEngines || {}).<ID> = { run }` and `module.exports` for Node.
- AMD-style models where the last quarter is only partly rolled (revenue reported, the rest estimated) need a "stub" quarter. See `amd-engine.js` in the repo.

## 5. Valuation methods by business

| Business | Methods (set `noPB: true` where book value does not matter) |
|---|---|
| Software, SaaS, internet (SNOW) | EV/Sales, P/FCF (adjusted FCF), P/E. No P/B. |
| Semis, hardware (AMD) | P/E, P/FCF, EV/Sales. No P/B. |
| Memory, other cyclicals (SK Hynix), financials | P/B (total, tangible, tangible ex net cash), P/E |

`val_default` gives a starting method, year and multiple for the base and downside cases. Say in the report that these are placeholders for Bobby to set.

## 6. Failure modes

| Symptom | Cause | Fix |
|---|---|---|
| Model sheet stops at row ~190 | Connector text is truncated | Read the downloaded xlsx |
| Base matches but upside/downside are off in later years | Up/down rows chain through CHOOSE rows | Port the chain (§2.3) |
| Saved case off by a constant from one quarter on | A missed plug or one-off row (other income, tax adjustment) | Print that column's formulas again and add the row |
| Consensus shares far below the model | VA diluted shares are GAAP (a loss excludes dilution) | Do not attach consensus to shares or FCF/share |
| 3Q consensus looks like an actual | The model's VA sheet still holds the pre-print consensus for the last quarter | Fine for beat math; say so in `src` |
| `qr_model` consensus rows show our estimates after a refresh | In reported quarters consensus equals actuals, so value matching is ambiguous | `refresh_qr_model.py` matches same-label rows first |
| Page shows the wrong years | `cases.js` defaults follow AMD's calendar | Set `PROF.<ID>.yrs` |
