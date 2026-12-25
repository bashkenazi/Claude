#!/usr/bin/env python3
"""Build the Supply/Demand pages that live inside Bobby Tech Daily.

Usage: python3 -I make_embed.py <template.html | sd/memory.html> <data_dir> <out_dir>

The template can be the bare template or an existing wrapped sd/<page>.html read from
Tech Daily (the wrapper lines are stripped), so the skill keeps one copy of the page code.

<data_dir> holds <slug>.json for every built tab. Writes into <out_dir>/sd/:
  memory.html + data/index-memory.json   (DRAM, NAND, HBM: the Memory prices section)
  abf.html    + data/index-abf.json      (ABF: the AI tab's ABF button)
  <group>.html + data/index-<group>.json for any other group in GROUPS
  data/<slug>.json (and data/<slug>-customers.json when present) copied for each tab.
Each page is a full HTML document (files beside the page are served without the
artifact skeleton) that sets window.SD_CONFIG = {title, index} before the template runs.
"""
import json, os, shutil, sys

GROUPS = {  # page -> (title, slugs in tab order)
    "memory": ("Memory supply & demand", ["dram", "nand", "hbm"]),
    "abf": ("ABF supply & demand", ["abf"]),
}
tpl, data_dir, out = sys.argv[1:4]
T = open(tpl).read()
if "window.SD_CONFIG=" in T.split("\n", 1)[0]:  # wrapped page: drop the first and last lines
    T = T.split("\n", 1)[1].rsplit("\n", 1)[0]
os.makedirs(os.path.join(out, "sd", "data"), exist_ok=True)
for page, (title, slugs) in GROUPS.items():
    tabs = []
    for slug in slugs:
        p = os.path.join(data_dir, f"{slug}.json")
        if not os.path.exists(p):
            continue
        d = json.load(open(p))
        shutil.copy(p, os.path.join(out, "sd", "data", f"{slug}.json"))
        cp = os.path.join(data_dir, f"{slug}-customers.json")  # Customers view (step 5c), optional
        if os.path.exists(cp):
            shutil.copy(cp, os.path.join(out, "sd", "data", f"{slug}-customers.json"))
        tabs.append({"slug": slug, "name": d.get("short_name") or d["name"], "as_of": d.get("model", {}).get("as_of", ""),
                     "model_file": d.get("model", {}).get("file", ""), "refreshed": d.get("refreshed", "")})
    if not tabs:
        continue
    json.dump({"tabs": tabs}, open(os.path.join(out, "sd", "data", f"index-{page}.json"), "w"), indent=1)
    cfg = json.dumps({"title": title, "index": f"data/index-{page}.json"})
    open(os.path.join(out, "sd", f"{page}.html"), "w").write(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<script>window.SD_CONFIG={cfg}</script></head><body>\n{T}\n</body></html>")
    print(f"sd/{page}.html: {', '.join(t['slug'] for t in tabs)}")
