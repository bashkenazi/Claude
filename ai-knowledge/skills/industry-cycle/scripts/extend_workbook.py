"""Add the cycle-analysis tabs to an industry workbook in the HDD_DRAM_NAND layout.

usage: python extend_workbook.py --workbook in.xlsx --ext ext.json --analysis analysis.json \
         --names names.json --out out.xlsx [--asof 2026-10-29]

Adds:
  Extended Data      blue hardcoded FactSet inputs (inventory, COGS, D&A, equity, debt, cash, shares,
                     buybacks, dividends, deferred income), annual + quarterly, same columns as the
                     Annual Data / Quarterly Data tabs, plus a formula block for invested capital.
  Returns (Annual)   live formulas: pre-tax ROIC, inventory days, capex/D&A, net cash/sales,
  Returns (Qtrly)    prepayments/sales (+ payout and share change, annual) per vendor and per industry,
                     industries via SUMPRODUCT over the existing include-flag blocks.
  Cycle Position, Peaks & Troughs, Consensus Implied, Valuation vs Cycle
                     values computed by build_cycle.py (labelled as such on each tab).
Then run recalc.py from the xlsx skill.
"""
import argparse, json
import openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter as CL

BLUE = Font(name="Arial", size=10, color="0000FF")
BLACK = Font(name="Arial", size=10)
GREEN = Font(name="Arial", size=10, color="008000")
BOLD = Font(name="Arial", size=10, bold=True)
TITLE = Font(name="Arial", size=12, bold=True)
NOTE = Font(name="Arial", size=9, italic=True, color="555555")
PCT, MULT, DAYS, MM = "0.0%;(0.0%);-", '0.0"x";(0.0"x");-', "0;(0);-", "#,##0;(#,##0);-"

EXT_METRICS = [("FF_INVEN", "Inventory ($mm)"), ("FF_COGS", "COGS ($mm)"), ("FF_DEP_EXP_CF", "D&A, cash flow ($mm)"),
               ("FF_SHLDRS_EQ", "Shareholders' equity ($mm)"), ("FF_DEBT", "Total debt ($mm)"),
               ("FF_CASH_ST", "Cash & ST investments ($mm)"), ("FF_DFD_INC_CURR", "Deferred income, current ($mm)"),
               ("FF_DFD_INC", "Deferred income, long-term ($mm)")]
EXT_ANNUAL_ONLY = [("FF_COM_SHS_OUT", "Common shares outstanding (mm)"), ("FF_STK_PURCH_CF", "Share repurchases ($mm)"),
                   ("FF_DIV_CF", "Dividends paid ($mm)")]

def find_blocks(ws):
    """{title: (header_row, {vendor_label: row})} for a Data tab."""
    out = {}
    r = 1
    while r <= ws.max_row:
        t = ws.cell(r, 1).value
        if isinstance(t, str) and ws.cell(r + 1, 1).value == "Company":
            rows = {}
            k = r + 2
            while ws.cell(k, 1).value:
                rows[ws.cell(k, 1).value] = k
                k += 1
            out[t] = (r + 1, rows)
            r = k
        else:
            r += 1
    return out

def block(blocks, prefix):
    for t, v in blocks.items():
        if t.startswith(prefix):
            return v
    raise KeyError(prefix)

def write_ext(ws, start, freq, src_ws, ext, names, metrics):
    hdr_row = 4
    periods = [src_ws.cell(hdr_row, c).value for c in range(2, src_ws.max_column + 1)]
    periods = [p for p in periods if p]
    labels = list(names.keys())
    pos = {}
    r = start
    for key, title in metrics:
        ws.cell(r, 1, title).font = BOLD
        ws.cell(r + 1, 1, "Company").font = BOLD
        for j, p in enumerate(periods):
            ws.cell(r + 1, 2 + j, str(p)).font = BOLD
        rows = {}
        for i, lab in enumerate(labels):
            rr = r + 2 + i
            ws.cell(rr, 1, lab).font = BLACK
            for j, p in enumerate(periods):
                x = ext.get(freq, {}).get(key, {}).get(names[lab], {}).get(str(p))
                if x is not None:
                    c = ws.cell(rr, 2 + j, x); c.font = BLUE; c.number_format = MM
            rows[lab] = rr
        pos[key] = rows
        r = r + 2 + len(labels) + 1
    # invested capital = equity + debt - cash (formula), blank when equity blank
    ws.cell(r, 1, "Invested capital = equity + debt − cash ($mm, formula)").font = BOLD
    ws.cell(r + 1, 1, "Company").font = BOLD
    for j, p in enumerate(periods):
        ws.cell(r + 1, 2 + j, str(p)).font = BOLD
    rows = {}
    for i, lab in enumerate(labels):
        rr = r + 2 + i
        ws.cell(rr, 1, lab).font = BLACK
        for j in range(len(periods)):
            col = CL(2 + j)
            e, d, c = (f"{col}{pos['FF_SHLDRS_EQ'][lab]}", f"{col}{pos['FF_DEBT'][lab]}", f"{col}{pos['FF_CASH_ST'][lab]}")
            cell = ws.cell(rr, 2 + j, f'=IF({e}="","",{e}+N({d})-N({c}))'); cell.font = BLACK; cell.number_format = MM
        rows[lab] = rr
    pos["IC"] = rows
    r = r + 2 + len(labels) + 1
    return pos, periods, r

def main():
    ap = argparse.ArgumentParser()
    for k in ("workbook", "ext", "analysis", "names", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--asof", default="")
    a = ap.parse_args()
    names = json.load(open(a.names)); ext = json.load(open(a.ext)); R = json.load(open(a.analysis))
    wb = openpyxl.load_workbook(a.workbook)
    AD, QD = wb["Annual Data"], wb["Quarterly Data"]
    Ab, Qb = find_blocks(AD), find_blocks(QD)
    for t in ("Extended Data", "Returns (Annual)", "Returns (Qtrly)", "Cycle Position", "Peaks & Troughs",
              "Consensus Implied", "Valuation vs Cycle"):
        if t in wb.sheetnames:
            del wb[t]
    X = wb.create_sheet("Extended Data")
    X.cell(1, 1, f"Extended FactSet inputs, USD $mm, calendarized as in Notes. Blue = hardcoded FactSet value (pulled {a.asof}); black = formula. Annual block first, quarterly below.").font = NOTE
    X.cell(3, 1, "ANNUAL").font = TITLE
    xa, pa, r = write_ext(X, 5, "A", AD, ext, names, EXT_METRICS + EXT_ANNUAL_ONLY)
    X.cell(r + 1, 1, "QUARTERLY").font = TITLE
    xq, pq, _ = write_ext(X, r + 3, "Q", QD, ext, names, EXT_METRICS)
    X.column_dimensions["A"].width = 42

    industries = R["industries"]
    inv_names = {v: k for k, v in names.items()}

    def returns_tab(title, freq, D, Db, xp, periods):
        ws = wb.create_sheet(title)
        ws.column_dimensions["A"].width = 44
        q = freq == "Q"
        ws.cell(1, 1, f"{'Quarterly' if q else 'Annual'} returns, efficiency and capital: live formulas on the Data and Extended Data tabs. "
                      "Industry rows use the include flags on the Data tab (1/0); ratios are Σ numerator ÷ Σ denominator.").font = NOTE
        sales, ebit, capex = block(Db, "Revenue"), block(Db, "EBIT"), block(Db, "Capex")
        fcf = block(Db, "Free cash flow")
        first = 6 if q else 3  # first column with a full lookback (Q: 4 quarters for LTM / avg IC; A: 1 year)
        first = 2 + (4 if q else 1)
        days = 91.25 if q else 365
        r = 3
        sheetD = f"'{D.title}'"; sheetX = "'Extended Data'"
        def ref(sheet, row, col):
            return f"{sheet}!{CL(col)}{row}"
        specs = [
            ("Pre-tax ROIC (EBIT" + (" LTM" if q else "") + " ÷ avg invested capital)", "roic", PCT),
            ("Inventory days", "dio", DAYS),
            ("Capex ÷ D&A", "capda", MULT),
            ("Net cash ÷ " + ("LTM " if q else "") + "sales", "net", PCT),
            ("Customer prepayments (deferred income) ÷ " + ("LTM " if q else "") + "sales", "dfd", PCT),
        ]
        if not q:
            specs += [("Buybacks + dividends ÷ FCF", "payout", PCT), ("Share count change y/y", "shchg", PCT)]
        for ind, members in industries.items():
            flag_hdr, flag_rows = block(Db, f"Include in {ind}")
            ws.cell(r, 1, ind).font = TITLE; r += 1
            for label, kind, fmt in specs:
                ws.cell(r, 1, f"{ind} — {label}").font = BOLD
                ws.cell(r + 1, 1, "Company").font = BOLD
                for j, p in enumerate(periods):
                    ws.cell(r + 1, 2 + j, str(p)).font = BOLD
                vrows = {}
                for i, v in enumerate(members):
                    lab = inv_names[v]; rr = r + 2 + i
                    ws.cell(rr, 1, lab).font = BLACK
                    vrows[lab] = rr
                    for j in range(len(periods)):
                        c = 2 + j
                        if c < first and kind in ("roic", "net", "dfd", "shchg"):
                            continue
                        S = lambda blk, cc=c: ref(sheetD, blk[1][lab], cc)
                        Xr = lambda key, cc=c: ref(sheetX, xp[key][lab], cc)
                        if q:
                            ltm = lambda blk: "SUM(" + ref(sheetD, blk[1][lab], c - 3) + ":" + ref(sheetD, blk[1][lab], c).split("!")[1] + ")"
                        else:
                            ltm = lambda blk: S(blk)
                        lag = 4 if q else 1
                        if kind == "roic":
                            f = (f'=IFERROR(IF(OR({Xr("IC")}="",{Xr("IC", c - lag)}=""),"",'
                                 f'IF(AVERAGE({Xr("IC")},{Xr("IC", c - lag)})>0,{ltm(ebit)}/AVERAGE({Xr("IC")},{Xr("IC", c - lag)}),"")),"")')
                        elif kind == "dio":
                            f = f'=IFERROR(IF(OR({Xr("FF_INVEN")}="",{Xr("FF_COGS")}=""),"",{Xr("FF_INVEN")}/{Xr("FF_COGS")}*{days}),"")'
                        elif kind == "capda":
                            f = f'=IFERROR(IF(OR({S(capex)}="",{Xr("FF_DEP_EXP_CF")}=""),"",{S(capex)}/{Xr("FF_DEP_EXP_CF")}),"")'
                        elif kind == "net":
                            f = f'=IFERROR(IF({Xr("FF_CASH_ST")}="","",({Xr("FF_CASH_ST")}-N({Xr("FF_DEBT")}))/{ltm(sales)}),"")'
                        elif kind == "dfd":
                            f = (f'=IFERROR(IF(AND({Xr("FF_DFD_INC_CURR")}="",{Xr("FF_DFD_INC")}=""),"",'
                                 f'(N({Xr("FF_DFD_INC_CURR")})+N({Xr("FF_DFD_INC")}))/{ltm(sales)}),"")')
                        elif kind == "payout":
                            f = (f'=IFERROR(IF(OR({S(fcf)}="",{S(fcf)}<=0),"",'
                                 f'(ABS(N({Xr("FF_STK_PURCH_CF")}))+ABS(N({Xr("FF_DIV_CF")})))/{S(fcf)}),"")')
                        elif kind == "shchg":
                            f = f'=IFERROR(IF(OR({Xr("FF_COM_SHS_OUT")}="",{Xr("FF_COM_SHS_OUT", c - 1)}=""),"",{Xr("FF_COM_SHS_OUT")}/{Xr("FF_COM_SHS_OUT", c - 1)}-1),"")'
                        cell = ws.cell(rr, c, f); cell.font = GREEN; cell.number_format = fmt
                # industry row (ratio of sums over included vendors)
                ir = r + 2 + len(members)
                ws.cell(ir, 1, f"{ind} industry").font = BOLD
                for j in range(len(periods)):
                    c = 2 + j
                    if kind == "shchg":
                        continue
                    if c < first and kind in ("roic", "net", "dfd"):
                        continue
                    terms_n, terms_d = [], []
                    for v in members:
                        lab = inv_names[v]
                        fl = ref(sheetD, flag_rows[lab], c)
                        Xr = lambda key, cc=c, lab=lab: ref(sheetX, xp[key][lab], cc)
                        S = lambda blk, cc=c, lab=lab: ref(sheetD, blk[1][lab], cc)
                        lt = (lambda blk, lab=lab: "SUM(" + ref(sheetD, blk[1][lab], c - 3) + ":" + CL(c) + str(blk[1][lab]) + ")") if q else (lambda blk, lab=lab: ref(sheetD, blk[1][lab], c))
                        lag = 4 if q else 1
                        if kind == "roic":
                            avg = f'AVERAGE({Xr("IC")},{Xr("IC", c - lag)})'
                            ok = f'AND({Xr("IC")}<>"",{Xr("IC", c - lag)}<>"",N({fl})=1)'
                            terms_n.append(f'IF({ok},IF({avg}>0,N({lt(ebit)}),0),0)')
                            terms_d.append(f'IF({ok},MAX({avg},0),0)')
                        elif kind == "dio":
                            ok = f'AND({Xr("FF_INVEN")}<>"",N({Xr("FF_COGS")})>0,N({fl})=1)'
                            terms_n.append(f'IF({ok},{Xr("FF_INVEN")},0)'); terms_d.append(f'IF({ok},{Xr("FF_COGS")},0)')
                        elif kind == "capda":
                            ok = f'AND({S(capex)}<>"",N({Xr("FF_DEP_EXP_CF")})>0,N({fl})=1)'
                            terms_n.append(f'IF({ok},{S(capex)},0)'); terms_d.append(f'IF({ok},{Xr("FF_DEP_EXP_CF")},0)')
                        elif kind == "net":
                            ok = f'AND({Xr("FF_CASH_ST")}<>"",N({fl})=1)'
                            terms_n.append(f'IF({ok},{Xr("FF_CASH_ST")}-N({Xr("FF_DEBT")}),0)'); terms_d.append(f'IF({ok},N({lt(sales)}),0)')
                        elif kind == "dfd":
                            ok = f'AND(OR({Xr("FF_DFD_INC_CURR")}<>"",{Xr("FF_DFD_INC")}<>""),N({fl})=1)'
                            terms_n.append(f'IF({ok},N({Xr("FF_DFD_INC_CURR")})+N({Xr("FF_DFD_INC")}),0)'); terms_d.append(f'IF({ok},N({lt(sales)}),0)')
                        elif kind == "payout":
                            ok = f'AND({S(fcf)}<>"",N({fl})=1)'
                            terms_n.append(f'IF({ok},ABS(N({Xr("FF_STK_PURCH_CF")}))+ABS(N({Xr("FF_DIV_CF")})),0)'); terms_d.append(f'IF({ok},N({S(fcf)}),0)')
                    mult = f"*{days}" if kind == "dio" else ""
                    den = "+".join(terms_d)
                    f = f'=IFERROR(IF(({den})<=0,"",({"+".join(terms_n)})/({den}){mult}),"")'
                    cell = ws.cell(ir, c, f); cell.font = BOLD; cell.number_format = fmt
                r = ir + 2
            r += 1
        ws.freeze_panes = "B3"

    returns_tab("Returns (Annual)", "A", AD, Ab, xa, pa)
    returns_tab("Returns (Qtrly)", "Q", QD, Qb, xq, pq)

    # ---- value tabs from analysis.json
    def vtab(title, note):
        ws = wb.create_sheet(title)
        ws.cell(1, 1, note).font = NOTE
        ws.column_dimensions["A"].width = 30
        return ws

    MET = {"gm": ("Gross margin", PCT), "em": ("EBIT margin", PCT), "roic": ("Pre-tax ROIC", PCT), "fcfm": ("FCF margin", PCT),
           "growth": ("Revenue growth y/y", PCT), "capint": ("Capex / sales", PCT), "cap_da": ("Capex / D&A", MULT),
           "dio": ("Inventory days", DAYS), "pe": ("P/E NTM", MULT), "pb": ("P/B", MULT)}
    ws = vtab("Cycle Position", "Values computed by build_cycle.py from this workbook and Extended Data. Latest quarter with full vendor coverage vs the industry's quarterly history since 4Q16 (valuation: monthly since Nov-2011).")
    hdr = ["Industry", "Metric", "Period", "Latest", "Percentile", "Min", "Median", "Max", "Vendors", "Partial period", "Partial value", "Partial vendors"]
    for j, h in enumerate(hdr):
        ws.cell(3, 1 + j, h).font = BOLD
    r = 4
    for ind, rows in R["position"].items():
        for m, x in rows.items():
            if m not in MET:
                continue
            lab, fmt = MET[m]
            p = x.get("partial") or {}
            vals = [ind, lab, x.get("last_period"), x.get("last"), x.get("pct_q"), x.get("min"), x.get("med"), x.get("max"),
                    ", ".join(R["names"].get(v, v) for v in (x.get("members_last") or [])), p.get("period"), p.get("value"),
                    ", ".join(R["names"].get(v, v) for v in (p.get("members") or []))]
            for j, v in enumerate(vals):
                c = ws.cell(r, 1 + j, v); c.font = BLACK
                if j in (3, 5, 6, 7, 10): c.number_format = fmt
                if j == 4: c.number_format = "0%"
            r += 1

    ws = vtab("Peaks & Troughs", "Values computed by build_cycle.py. Zig-zag on annual industry gross margin, 5-point reversal threshold; the last row per industry is the leg in progress. P/B and P/E = industry average over the calendar year.")
    hdr = ["Industry", "Year", "Turn", "Gross margin", "Δ vs prior turn (pts)", "Years", "EBIT margin", "ROIC", "Capex/sales", "FCF margin", "Rev growth", "P/B", "P/E NTM"]
    for j, h in enumerate(hdr):
        ws.cell(3, 1 + j, h).font = BOLD
    r = 4
    for ind, t in R["turns"].items():
        for x in t["annual"]:
            vals = [ind, x["period"], x["kind"], x["gm"], (x.get("chg_gm") or 0) * 100 if x.get("chg_gm") is not None else None,
                    x.get("years"), x.get("em"), x.get("roic"), x.get("capint"), x.get("fcfm"), x.get("growth"), x.get("pb"), x.get("pe")]
            fm = [None, None, None, PCT, "0.0", "0", PCT, PCT, PCT, PCT, PCT, MULT, MULT]
            for j, v in enumerate(vals):
                c = ws.cell(r, 1 + j, v); c.font = BLACK
                if fm[j]: c.number_format = fm[j]
            r += 1
        r += 1

    ws = vtab("Consensus Implied", "Values: FactSet consensus mean, rolling FY1–FY3, USD, summed across vendors; margins = Σ metric ÷ Σ sales. Consensus EBIT is the Street basis (mostly non-GAAP); history is FactSet standardized operating income.")
    hdr = ["Industry", "Vendor", "Fiscal year end", "Sales ($mm)", "Gross margin", "EBIT margin", "Capex / sales"]
    for j, h in enumerate(hdr):
        ws.cell(3, 1 + j, h).font = BOLD
    r = 4
    for ind, Cn in R.get("consensus", {}).items():
        ws.cell(r, 1, ind).font = BOLD
        ws.cell(r, 2, f"Best annual actual: GM {Cn['peak_gm'][1]:.1%} ({Cn['peak_gm'][0]}), EBIT {Cn['peak_em'][1]:.1%} ({Cn['peak_em'][0]})").font = NOTE
        r += 1
        for x in Cn["agg"]:
            for j, v in enumerate([ind, "Industry", x["fy"], x["sales"], x["gm"], x["em"], x["capint"]]):
                c = ws.cell(r, 1 + j, v); c.font = BOLD
                c.number_format = MM if j == 3 else PCT
            r += 1
        for v, rows in Cn["vendor"].items():
            for x in rows:
                for j, val in enumerate([ind, R["names"].get(v, v), x.get("end"), x.get("sales"), x.get("gm"), x.get("em"), x.get("capint")]):
                    c = ws.cell(r, 1 + j, val); c.font = BLACK
                    c.number_format = MM if j == 3 else PCT
                r += 1
        r += 1

    ws = vtab("Valuation vs Cycle", "Values computed by build_cycle.py from the Valuation Data tab. 12-month forward USD price return, weighted by starting market cap, bucketed by the industry's starting P/B or P/E NTM quintile (1 = cheapest).")
    hdr = ["Industry", "Basis", "Quintile", "Low", "High", "Months", "Avg return", "Median", "Hit rate"]
    for j, h in enumerate(hdr):
        ws.cell(3, 1 + j, h).font = BOLD
    r = 4
    for ind, qs in R["val"]["quintiles"].items():
        for basis, rows in qs.items():
            for x in rows:
                vals = [ind, "P/B" if basis == "pb" else "P/E NTM", x["q"], x.get("lo"), x.get("hi"), x["n"], x["avg"], x["median"], x["hit"]]
                for j, v in enumerate(vals):
                    c = ws.cell(r, 1 + j, v); c.font = BLACK
                    if j in (3, 4): c.number_format = MULT
                    if j in (6, 7, 8): c.number_format = "0%"
                r += 1
    wb.save(a.out)
    print("saved", a.out)

if __name__ == "__main__":
    main()
