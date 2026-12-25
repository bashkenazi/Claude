#!/usr/bin/env python3
"""Extract the ticker list from Bobby's Bloomberg chart-pack PDFs (OneDrive Charts folder).

Each pack is a Bloomberg Enterprise Reporting PDF, two charts per page, with the security named in
text as "AIXA GY Equity (AIXTRON SE)". The chart images are not read; only the names are.
Packs are grouped by theme (one pack = one basket); the basket label is the pack's first two tickers
unless Bobby has named it.

Output JSON: {"packs":[{"file","chart_date","n","tickers":[{"bbg","factset","name"}]}],
              "unique":[...], "unmapped":[...]}

Usage: python chart_tickers.py <pdf> [<pdf> ...] --out charts.json
"""
import json, re, subprocess, sys

# Bloomberg exchange code -> FactSet region suffix (ticker-region format for FactSet_GlobalPrices)
BBG_TO_FDS = {
    "US": "US", "UN": "US", "UW": "US", "UQ": "US", "UR": "US", "UA": "US", "UP": "US",
    "CN": "CA", "CT": "CA",
    "GY": "DE", "GR": "DE", "GF": "DE",
    "FP": "FR", "NA": "NL", "BB": "BE", "IM": "IT", "SM": "ES", "SS": "SE", "DC": "DK",
    "FH": "FI", "NO": "NO", "SW": "CH", "SE": "CH", "VX": "CH", "LN": "GB", "ID": "IE", "AV": "AT",
    "JT": "JP", "JP": "JP",
    "KS": "KR", "KQ": "KR",
    "TT": "TW", "TO": "TW",
    "HK": "HK",
    "CH": "CN", "C1": "CN", "C2": "CN",  # Shanghai / Shenzhen A-shares
    "IN": "IN", "IB": "IN", "IS": "IN", "KP": "KR",
    "SP": "SG", "AU": "AU", "AT": "AU", "IT": "IL",
}
LINE = re.compile(r"^(\S+(?: \S+)?) (\S{2}) Equity \((.+?)\)?$")


def pdf_text(path):
    return subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True).stdout


def parse(path):
    text = pdf_text(path)
    m = re.search(r"Chart - (\d{1,2})/(\d{1,2})/(\d{4})", text)
    date = f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}" if m else None
    seen, out = set(), []
    for raw in re.findall(r"([A-Z0-9][A-Z0-9./]*(?: [A-Z0-9./]+)?) ([A-Z][A-Z0-9]) Equity \(([^)\n]*?)(?:\)|\.\.\.|\s{2,}|$)", text, flags=re.M):
        code, exch, name = raw
        bbg = f"{code} {exch}"
        if bbg in seen:
            continue
        seen.add(bbg)
        region = BBG_TO_FDS.get(exch)
        out.append({"bbg": bbg, "factset": f"{code.replace('/', '.')}-{region}" if region else None,
                    "name": name.rstrip(". ").strip()})
    return {"file": path.rsplit("/", 1)[-1], "chart_date": date, "n": len(out), "tickers": out}


def main():
    args = sys.argv[1:]
    out_path = None
    if "--out" in args:
        i = args.index("--out"); out_path = args[i + 1]; args = args[:i] + args[i + 2:]
    packs = [parse(p) for p in args]
    uniq = {}
    for p in packs:
        for t in p["tickers"]:
            uniq.setdefault(t["bbg"], dict(t, packs=[]))["packs"].append(p["file"])
    unmapped = [t["bbg"] for t in uniq.values() if not t["factset"]]
    res = {"packs": packs, "unique": list(uniq.values()), "unmapped": unmapped}
    json.dump(res, open(out_path, "w") if out_path else sys.stdout, indent=1)
    dates = sorted({p["chart_date"] for p in packs if p["chart_date"]})
    print(f"packs={len(packs)} charts={sum(p['n'] for p in packs)} unique={len(uniq)} "
          f"unmapped={len(unmapped)} chart_dates={dates}", file=sys.stderr)


if __name__ == "__main__":
    main()
