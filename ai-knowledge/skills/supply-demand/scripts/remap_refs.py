#!/usr/bin/env python3
"""Remap a spec's row refs when a refreshed workbook inserts or deletes rows.

Usage: python3 -I remap_refs.py <old.xlsx> <new.xlsx> <spec.json> [--write]

For every 'Sheet!rN' ref in the spec, finds the row in the new workbook whose values
(columns C onward) match the old row exactly, and prints old -> new. With --write it
rewrites the spec in place. Rows with no exact match are listed as CHANGED: those are
real number changes (or moved and edited rows), so check them by label before trusting.
"""
import json, re, sys, openpyxl

def sig(row):
    return tuple(round(v, 4) if isinstance(v, (int, float)) and not isinstance(v, bool) else v for v in row[2:])

old, new, spec_p = sys.argv[1:4]
write = "--write" in sys.argv
A = openpyxl.load_workbook(old, read_only=True, data_only=True)
B = openpyxl.load_workbook(new, read_only=True, data_only=True)
s = open(spec_p).read()
refs = sorted(set(re.findall(r'"([^"!]+)!r(\d+)"', s)), key=lambda x: (x[0], int(x[1])))
rows_a, rows_b, idx_b, mp, changed = {}, {}, {}, {}, []
for sheet, r in refs:
    if sheet not in rows_a:
        rows_a[sheet] = [list(x) for x in A[sheet].iter_rows(values_only=True)]
        rows_b[sheet] = [list(x) for x in B[sheet].iter_rows(values_only=True)] if sheet in B.sheetnames else []
        idx_b[sheet] = {}
        for i, row in enumerate(rows_b[sheet]):
            idx_b[sheet].setdefault(sig(row), []).append(i + 1)
    r = int(r)
    cands = idx_b[sheet].get(sig(rows_a[sheet][r - 1]), [])
    label = rows_a[sheet][r - 1][1] if len(rows_a[sheet][r - 1]) > 1 else ""
    if len(cands) == 1:
        mp[(sheet, r)] = cands[0]
        if cands[0] != r:
            print(f"{sheet}!r{r} -> r{cands[0]}  {label}")
    else:
        changed.append(f"{sheet}!r{r} {label} ({len(cands)} matches)")
print(f"{len(mp)} refs matched exactly, {sum(1 for (k, v) in mp.items() if v != k[1])} moved")
for c in changed:
    print("CHANGED:", c)
if write:
    s = re.sub(r'"([^"!]+)!r(\d+)"', lambda m: f'"{m.group(1)}!r{mp.get((m.group(1), int(m.group(2))), int(m.group(2)))}"', s)
    open(spec_p, "w").write(s)
    print("spec rewritten")
