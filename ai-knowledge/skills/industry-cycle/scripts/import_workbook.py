"""Read an existing industry-cycle workbook (the HDD_DRAM_NAND layout) into core.json.

usage: python import_workbook.py workbook.xlsx --names names.json --out core.json
names.json maps the workbook's row labels to vendor keys, e.g. {"Seagate (STX)": "STX"}.
core.json: {"A"/"Q": {metric: {vendor: {period: v}}}, "flags": {"A"/"Q": {industry: {vendor: {period: 0/1}}}},
            "val": {"months": [...], series: {vendor: [...]}}}
Core metric keys: SALES, GP, EBIT, CAPEX, CFO, FCF.
"""
import argparse, json, openpyxl, datetime as dt

BLOCKS = {"Revenue": "SALES", "Gross profit": "GP", "EBIT": "EBIT", "Capex": "CAPEX",
          "Cash from operations": "CFO", "Free cash flow": "FCF"}

def read_data_tab(ws, names):
    out, flags = {}, {}
    rows = list(ws.iter_rows(values_only=True))
    i = 0
    while i < len(rows):
        title = rows[i][0]
        if isinstance(title, str) and i + 1 < len(rows) and rows[i + 1][0] == "Company":
            hdr = [str(x) if x is not None else None for x in rows[i + 1]]
            key = next((v for k, v in BLOCKS.items() if title.startswith(k)), None)
            flag = None
            if title.startswith("Include in"):
                flag = title.split("Include in ")[1].split(" industry")[0].split(" aggregate")[0].strip()
            j = i + 2
            while j < len(rows) and rows[j][0]:
                v = names.get(rows[j][0])
                if v:
                    vals = {hdr[c]: rows[j][c] for c in range(1, len(hdr)) if hdr[c] and rows[j][c] is not None}
                    if key:
                        out.setdefault(key, {})[v] = vals
                    elif flag:
                        flags.setdefault(flag, {})[v] = vals
                j += 1
            i = j
        else:
            i += 1
    return out, flags

def read_valuation(ws, names):
    rows = list(ws.iter_rows(values_only=True))
    hdr3, hdr4 = rows[2], rows[3]
    blocks = {}
    cur = None
    for c, h in enumerate(hdr3):
        if h:
            cur = h
        if cur and hdr4[c]:
            blocks.setdefault(cur, {})[hdr4[c]] = c
    months = [r[0].date().isoformat() for r in rows[4:] if isinstance(r[0], dt.datetime)]
    n = len(months)
    want = {"Price (USD)": "px_usd", "Market cap (USD mm) = price USD × shares": "mcap",
            "P/B = price × shares / equity": "pb", "P/E NTM": "pe", "P/E NTM+1": "pe2",
            "Book yield = equity / mkt cap (local)": "by", "NTM earnings yield": "ey",
            "NTM+1 earnings yield": "ey2",
            "Include in HDD aggregate (1/0)": "f_HDD", "Include in DRAM aggregate (1/0)": "f_DRAM",
            "Include in NAND aggregate (1/0)": "f_NAND"}
    vnames = {"Seagate": "STX", "Western Digital": "WDC", "Micron": "MU", "SK hynix": "SKH", "Nanya": "NANYA",
              "SanDisk legacy": "SNDK_OLD", "Sandisk (SNDK)": "SNDK", "Kioxia": "KIOXIA", "Samsung (memo)": "SAMSUNG"}
    val = {"months": months}
    for b, key in want.items():
        for col_name, c in blocks.get(b, {}).items():
            v = vnames.get(col_name)
            if not v:
                continue
            series = []
            for r in rows[4:4 + n]:
                x = r[c]
                series.append(x if isinstance(x, (int, float)) else None)
            val.setdefault(key, {})[v] = series
    return val

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workbook"); ap.add_argument("--names", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    names = json.load(open(a.names))
    wb = openpyxl.load_workbook(a.workbook, data_only=True)
    A, fA = read_data_tab(wb["Annual Data"], names)
    Q, fQ = read_data_tab(wb["Quarterly Data"], names)
    val = read_valuation(wb["Valuation Data"], names) if "Valuation Data" in wb.sheetnames else None
    json.dump({"A": A, "Q": Q, "flags": {"A": fA, "Q": fQ}, "val": val}, open(a.out, "w"))
    print("annual metrics", list(A), "flags", list(fA), "| quarterly", list(Q), list(fQ),
          "| months", len(val["months"]) if val else 0)

if __name__ == "__main__":
    main()
