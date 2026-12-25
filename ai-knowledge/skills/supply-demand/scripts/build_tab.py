#!/usr/bin/env python3
"""Build one industry tab (data/<slug>.json) from a spec + the model workbook.

Usage:
  python build_tab.py <model.xlsx> <spec.json> <out_dir> [--index <existing index.json>]

Why: every number on the page should come from the model's own cells, not be
retyped. The spec names rows by reference ("ABF Demand!r23"); this script reads
those rows, aligns them to the spec's periods using the nearest period header
above the row, applies scale, and writes the tab JSON plus an updated
data/index.json (other tabs kept; this tab added or replaced).

Value sources inside the spec (anywhere a series is expected):
  "ref":    "Sheet!r23"                 -> that row
  "sum":    ["Sheet!r5", "Sheet!r6"]    -> element-wise sum
  "div":    ["Sheet!r5", "Sheet!r19"]   -> a / b   (e.g. content per unit)
  "values": [..]                        -> literal (only for things not in the model)
  optional "scale": 1e-6, "pct": true (values are fractions shown as %),
  "mask": ["2028E"] (blank periods where the model's formulas were not extended)

Prints a check line per series (first / last forecast value) so you can compare
against the extract before publishing.
"""
import json, re, sys, os, argparse
import openpyxl

PERIOD = re.compile(r"^(?:(?:19|20)\d{2}[EFA]?|[1-4]Q\d{2}[EFA]?|[12]H\d{2}[EF]?|CY\d{2}[EF]?|FY\d{2}[EF]?)$", re.I)


def norm(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool) and 1990 <= v <= 2040 and float(v).is_integer():
        return str(int(v))
    if isinstance(v, str):
        s = v.strip().replace("'", "").upper()
        if PERIOD.match(s):
            return s
        m = re.match(r"^(?:END|YE|Y-END)[- ]?((?:19|20)\d{2})$", s)   # "end-2024" year-end columns
        if m:
            return m.group(1)
    if hasattr(v, "year") and hasattr(v, "month"):
        return f"{v.year}-{v.month:02d}"
    return None


def key(p):  # 2026E == 2026F == 2026
    return re.sub(r"[EFA]$", "", p.upper())


class Book:
    def __init__(self, path):
        self.wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        self.rows = {}

    def sheet(self, name):
        if name not in self.rows:
            self.rows[name] = [list(r) for r in self.wb[name].iter_rows(values_only=True)]
        return self.rows[name]

    def header_for(self, name, r):
        rows = self.sheet(name)
        for i in range(r - 1, -1, -1):
            h = {j: norm(v) for j, v in enumerate(rows[i]) if norm(v)}
            if len(h) >= 4:
                return h
        best = {}
        for row in rows[:80]:
            h = {j: norm(v) for j, v in enumerate(row) if norm(v)}
            if len(h) > len(best):
                best = h
        return best

    def row(self, ref, periods):
        m = re.match(r"^(.*)!r(\d+)$", ref)
        if not m:
            raise ValueError(f"bad ref {ref}")
        name, r = m.group(1), int(m.group(2))
        rows = self.sheet(name)
        if r - 1 >= len(rows):
            raise ValueError(f"{ref} past end of sheet")
        hdr = self.header_for(name, r - 1)
        col = {}
        for j, p in hdr.items():
            col.setdefault(key(p), j)
        out = []
        for p in periods:
            j = col.get(key(p))
            v = rows[r - 1][j] if j is not None and j < len(rows[r - 1]) else None
            out.append(float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None)
        return out


def series(book, spec, periods):
    if "values" in spec:
        vals = spec["values"]
    elif "ref" in spec:
        vals = book.row(spec["ref"], periods)
    elif "sum" in spec:
        parts = [book.row(x, periods) for x in spec["sum"]]
        vals = [None if all(p[i] is None for p in parts) else sum(p[i] or 0 for p in parts) for i in range(len(periods))]
    elif "div" in spec:
        a, b = (book.row(x, periods) for x in spec["div"])
        vals = [x / y if x is not None and y else None for x, y in zip(a, b)]
    else:
        raise ValueError(f"no value source in {spec.get('name') or spec.get('id')}")
    sc = spec.get("scale")
    if sc:
        vals = [v * sc if v is not None else None for v in vals]
    for p in spec.get("mask", []):          # periods where the model's formulas were not extended
        if p in periods:
            vals[periods.index(p)] = None
    return [round(v, 6) if v is not None else None for v in vals]


def resolve(book, obj, periods, log, path=""):
    if isinstance(obj, dict):
        is_cell = lambda x: isinstance(x, str) and re.search(r"!r\d+$", x)
        if is_cell(obj.get("ref")) or isinstance(obj.get("sum"), list) or isinstance(obj.get("div"), list):
            obj = dict(obj)
            obj["values"] = series(book, obj, periods)
            src = obj.get("ref") or obj.get("sum") or obj.get("div")
            for k in ("ref", "sum", "div", "scale", "mask"):
                obj.pop(k, None)
            obj["src"] = src
            v = obj["values"]
            nn = [x for x in v if x is not None]
            log.append(f"  {path}/{obj.get('name', obj.get('id'))}: {len(nn)}/{len(v)} values, first={nn[0] if nn else None}, last={nn[-1] if nn else None}")
            if not nn:
                log.append(f"  !! EMPTY series at {path} — check the row ref and header")
            return obj
        return {k: resolve(book, v, periods, log, f"{path}/{k}") for k, v in obj.items()}
    if isinstance(obj, list):
        return [resolve(book, v, periods, log, path) for v in obj]
    return obj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("spec"); ap.add_argument("out_dir")
    ap.add_argument("--index", help="existing data/index.json to merge into")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    periods = spec["periods"]
    book = Book(a.model)
    log = []
    tab = resolve(book, spec, periods, log)
    os.makedirs(os.path.join(a.out_dir, "data"), exist_ok=True)
    out = os.path.join(a.out_dir, "data", f"{tab['slug']}.json")
    json.dump(tab, open(out, "w"), separators=(",", ":"))
    idx = {"tabs": []}
    if a.index and os.path.exists(a.index):
        idx = json.load(open(a.index))
    entry = {"slug": tab["slug"], "name": tab.get("short_name") or tab["name"], "as_of": tab.get("model", {}).get("as_of", ""),
             "model_file": tab.get("model", {}).get("file", ""), "refreshed": tab.get("refreshed", "")}
    tabs = [t for t in idx.get("tabs", []) if t["slug"] != tab["slug"]]
    pos = next((i for i, t in enumerate(idx.get("tabs", [])) if t["slug"] == tab["slug"]), None)
    tabs.insert(pos if pos is not None else len(tabs), entry)
    json.dump({"tabs": tabs}, open(os.path.join(a.out_dir, "data", "index.json"), "w"), indent=1)
    print("\n".join(log))
    print(f"wrote {out} ({os.path.getsize(out):,} bytes); index has {len(tabs)} tab(s): {', '.join(t['slug'] for t in tabs)}")


if __name__ == "__main__":
    main()
