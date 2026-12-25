#!/usr/bin/env python3
"""Build the Customers view (data/<slug>-customers.json) for one industry tab.

Usage:
  python3 -I build_customers.py <model.xlsx> <tab.json> <customers_spec.json> <out.json> [--scan-abf]

Why: the Customers tab answers "who buys this industry's output, how is that mix changing,
and which suppliers win at each customer". Customer shares of demand must come from the
model's own cells (like every other number on the page); supplier shares at each customer
come from Supabase datapoints (SB ids) and are written by Claude into the spec's "curated" block.

customers_spec.json:
{
  "slug": "abf",
  "years": ["2025","2026E","2027E","2028E"],
  "basis_labels": {"area": "By area", "value": "By value"},   # area = the tab's demand unit (m², bits…)
  "area_unit": "M m²/yr (layer-weighted)", "value_unit": "US$ M",
  "segments": {                                  # keys = names in tab.demand.segments
    "AI GPU": {
      "value_rows": ["AI GPU"],                  # tab.demand_build rows whose "revenue" is this segment's value
      "members": [                               # customers inside the segment; weights from model cells
        {"customer": "NVIDIA", "parts": [{"mul": ["AI GPU!r22", "AI GPU!r21"]}, ...], "how": "Blackwell, Rubin"},
        {"customer": "AMD", "parts": [...]}
      ]},
    "Other (FPGA, ...)": {"value_rows": ["Auto", "Other (...)"], "customer": "Other (FPGA, auto, console)"}  # whole segment to one customer
  },
  "meta": {"NVIDIA": {"buys": "...", "main": "..."}},
  "curated": {crosscheck, suppliers, matrix, exposure, changing, gaps, method}  # written by Claude from Supabase rows
}
A part is {"ref": "Sheet!r10"}, {"sum": [...]}, {"mul": [a, b]} (e.g. area × layers) or {"values": [...]}.
Within a segment each customer's share = its weight ÷ the sum of member weights, applied to the
model's segment total (area) and to the segment's revenue (value). Shares therefore always add to 100%.

--scan-abf prints the ABF chip-level members from the broker ABF model's chip sheets
(blocks of "<Vendor> total units" then per-chip Package size / L / W / H (layer count) / Total rows),
so a refreshed workbook with moved rows needs no hand edits.
"""
import json, re, sys, argparse, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_tab import Book  # same period alignment as the tab build


def part_vals(book, part, years):
    if "values" in part:
        return [float(v) if v is not None else 0.0 for v in part["values"]]
    if "ref" in part:
        return [v or 0.0 for v in book.row(part["ref"], years)]
    if "sum" in part:
        rows = [book.row(r, years) for r in part["sum"]]
        return [sum((r[i] or 0.0) for r in rows) for i in range(len(years))]
    if "mul" in part:
        a, b = (book.row(r, years) for r in part["mul"])
        return [(x or 0.0) * (y or 0.0) for x, y in zip(a, b)]
    raise ValueError(f"bad part {part}")


def scan_abf(book, sheets):
    """ABF broker model: per chip, Total (M sq mm) x H (layer count), grouped by vendor header."""
    out = {}
    for sh in sheets:
        rows = book.sheet(sh)
        vend = None; layers = None; chip = None; members = {}
        for i, r in enumerate(rows, 1):
            lab = r[1] if len(r) > 1 else None
            if not isinstance(lab, str):
                continue
            l = lab.strip()
            m = re.match(r"(.+?) total (units|area)", l, re.I)
            if m:
                vend = m.group(1).strip(); continue
            low = l.lower()
            if low.startswith("h (layer"):
                layers = f"{sh}!r{i}"; continue
            if low.startswith("total (m sq mm)") and vend and layers:
                members.setdefault(vend, {"customer": vend, "parts": [], "chips": []})
                members[vend]["parts"].append({"mul": [f"{sh}!r{i}", layers]})
                members[vend]["chips"].append(chip)
                layers = None; continue
            if not low.startswith(("package", "l (mm", "w (mm")):
                chip = l
        out[sh] = list(members.values())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("tab"); ap.add_argument("spec"); ap.add_argument("out")
    ap.add_argument("--scan-abf", nargs="*", help="sheet names to scan (ABF broker model layout)")
    a = ap.parse_args()
    book = Book(a.model)
    if a.scan_abf is not None:
        print(json.dumps(scan_abf(book, a.scan_abf or ["AI GPU", "AI ASIC", "Server", "PC CPU", "PC GPU", "Networking", "Others"]), indent=1))
        return
    tab = json.load(open(a.tab)); spec = json.load(open(a.spec))
    years = spec["years"]; P = tab["periods"]; idx = {p: i for i, p in enumerate(P)}
    seg_area = {s["name"]: s["values"] for s in tab["demand"]["segments"]}
    rev = {r["name"]: r.get("revenue", {}).get("values") for r in tab.get("demand_build", {}).get("rows", [])}
    TA = [sum((seg_area[s][idx[y]] or 0) for s in seg_area) for y in years]
    TR = [sum((v[idx[y]] or 0) for v in rev.values() if v) for y in years]
    cust = {}
    missing = [s for s in seg_area if s not in spec["segments"]]
    if missing:
        sys.exit(f"segments not mapped in spec: {missing}")
    log = []
    for sname, sd in spec["segments"].items():
        area = [seg_area[sname][idx[y]] or 0 for y in years]
        val = [sum(((rev.get(r) or [0] * len(P))[idx[y]] or 0) for r in sd.get("value_rows", [])) for y in years]
        if "customer" in sd:
            members = [{"customer": sd["customer"], "w": [1.0] * len(years), "how": sd.get("how", "")}]
        else:
            members = [{"customer": m["customer"], "w": [sum(x) for x in zip(*[part_vals(book, p, years) for p in m["parts"]])], "how": m.get("how", "")} for m in sd["members"]]
        W = [sum(m["w"][i] for m in members) for i in range(len(years))]
        for m in members:
            sh = [m["w"][i] / W[i] if W[i] else 0 for i in range(len(years))]
            e = cust.setdefault(m["customer"], {"area": [0] * len(years), "value": [0] * len(years), "parts": []})
            av = [area[i] * sh[i] for i in range(len(years))]; vv = [val[i] * sh[i] for i in range(len(years))]
            e["area"] = [x + y for x, y in zip(e["area"], av)]; e["value"] = [x + y for x, y in zip(e["value"], vv)]
            e["parts"].append({"seg": sname, "how": m["how"], "share_of_segment": [round(x, 4) for x in sh]})
        log.append(f"  {sname}: " + ", ".join(f"{m['customer']} {100 * m['w'][2] / W[2]:.0f}%" if W[2] else m['customer'] for m in members))
    meta = spec.get("meta", {})
    rows = []
    for c, e in cust.items():
        rows.append({"customer": c, "buys": meta.get(c, {}).get("buys", ""), "main": meta.get(c, {}).get("main", ""),
                     "area": [round(x, 3) for x in e["area"]], "area_share": [round(x / TA[i], 4) if TA[i] else 0 for i, x in enumerate(e["area"])],
                     "value": [round(x) for x in e["value"]], "value_share": [round(x / TR[i], 4) if TR[i] else 0 for i, x in enumerate(e["value"])],
                     "parts": e["parts"]})
    rows.sort(key=lambda r: -r["value_share"][min(2, len(years) - 1)])
    for i in range(len(years)):
        for k in ("area_share", "value_share"):
            s = sum(r[k][i] for r in rows)
            if abs(s - 1) > 0.01:
                log.append(f"  !! {k} {years[i]} sums to {s:.3f}")
    doc = {"slug": spec["slug"], "years": years, "basis_labels": spec.get("basis_labels", {"area": "By area", "value": "By value"}),
           "area_unit": spec.get("area_unit", tab["demand"].get("unit", "")), "value_unit": spec.get("value_unit", "US$ M"),
           "total_area": [round(x, 3) for x in TA], "total_value": [round(x) for x in TR],
           "model": f"{tab.get('model', {}).get('file', '')} ({tab.get('model', {}).get('source', '')}, as of {tab.get('model', {}).get('as_of', '')})",
           "rows": rows}
    doc.update(spec.get("curated", {}))
    json.dump(doc, open(a.out, "w"), ensure_ascii=False, allow_nan=False)
    print("\n".join(log))
    print(f"wrote {a.out}: {len(rows)} customers, {len(doc.get('matrix', []))} supplier rows")


if __name__ == "__main__":
    main()
