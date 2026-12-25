"""Render the dashboard page from analysis.json + callouts.json.

usage: python render_dashboard.py --analysis analysis.json --callouts callouts.json \
         --meta meta.json --template ../assets/dashboard_template.html --out page.html
meta.json: {"subtitle": "...", "method": ["..."], "inputs": ["..."], "footer": "Generated ..."}
Text in callouts/meta may use **bold**; everything else is escaped by the page.
"""
import argparse, json

def main():
    ap = argparse.ArgumentParser()
    for k in ("analysis", "callouts", "meta", "template", "out"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    D = json.load(open(a.analysis)); C = json.load(open(a.callouts)); M = json.load(open(a.meta))
    D.update(M)
    # drop bulky fields the page never reads
    for f in ("A", "Q"):
        for v in D[f]["vendor"].values():
            for row in v.values():
                for k in ("inv", "cogs", "da", "ic", "avg_ic", "ebit_ltm", "sales_ltm", "cash", "debt", "gp", "cfo"):
                    row.pop(k, None)
        for ind in D[f]["agg"].values():
            for row in ind.values():
                row.pop("cov", None)
    js = lambda o: json.dumps(o, separators=(",", ":"), default=lambda x: None).replace("</", "<\\/")
    html = open(a.template).read()
    html = html.replace("__DATA__", js(D)).replace("__CALLOUTS__", js(C)).replace("__TITLE__", D.get("title") or "Industry cycle")
    open(a.out, "w").write(html)
    print("wrote", a.out, round(len(html) / 1e6, 2), "MB")

if __name__ == "__main__":
    main()
