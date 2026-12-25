#!/usr/bin/env python3
"""Build the publishable page: <run_dir>/site/index.html + data.json, and site/embed/index.html
(the same page as a full document, for the 13F tab of Bobby Tech Daily).

Usage: python build_artifact.py <run_dir> <skill_dir> "<generated ET timestamp>" <est_tokens>
Reads <run_dir>/data.json (from analyze.py) and <run_dir>/summary.json (written by Claude).
"""
import json, os, shutil, sys

run_dir, skill_dir, generated, tokens = sys.argv[1:5]
site = os.path.join(run_dir, "site"); os.makedirs(site, exist_ok=True)
summary = json.load(open(os.path.join(run_dir, "summary.json")))
html = open(os.path.join(skill_dir, "assets", "template.html")).read()
html = html.replace("/*__SUMMARY__*/null", json.dumps(summary).replace("</", "<\\/"))
html = html.replace("/*__META__*/null", json.dumps({"generated": generated, "tokens": tokens}))
open(os.path.join(site, "index.html"), "w").write(html)
shutil.copy(os.path.join(run_dir, "data.json"), os.path.join(site, "data.json"))
# The same page as a standalone document, for publishing beside Bobby Tech Daily as 13f/index.html
# (supporting HTML files are served without the artifact skeleton, so this one carries its own).
embed = os.path.join(site, "embed"); os.makedirs(embed, exist_ok=True)
open(os.path.join(embed, "index.html"), "w").write(
    '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width,initial-scale=1">\n</head><body style="margin:0">\n'
    + html + '\n</body></html>\n')
print(os.path.join(site, "index.html"))
