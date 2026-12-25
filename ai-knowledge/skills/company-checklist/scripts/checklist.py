#!/usr/bin/env python3
"""Company checklist helper: score, fold and validate the per-company checklist.

The checklist definition is Bobby Tech Daily's stk/checklist.json (52 items, 14 sections; v3 2026-12-24).
A company's answers live in the Tech Daily database at stock_std/<KEY>.check:
    {item_id: {"s": status, "a": [1-2 answer bullets], "n": source note, "d": "YYYY-MM-DD", "t": tab}}

Commands (all print JSON):
  score    --checklist CL --doc DOC        counts, % complete (same formula as the page), section
                                           tallies, gaps, and initiation-required status
  fold     --checklist CL --doc DOC        the check map with retired (merged) ids folded into the
                                           item that replaced them, plus the retired keys to delete
  validate --checklist CL --check NEW      errors and warnings for a check map before it is written

DOC may be the raw stock_std document, or a db_get file (one JSON object per line, with "data").
"""
import argparse, json, re, sys
from datetime import date

STATUSES = {"done", "part", "todo", "hum", "na"}
RANK = {"done": 4, "part": 3, "hum": 2, "todo": 1, "na": 0}
ALLOWED_TAGS = re.compile(r"</?(b|i|u|em|strong|br)\b[^>]*>|<a href=\"https://[^\"<>\s]+\"[^>]*>|</a>", re.I)  # links: https only, shown as "note"
ANY_TAG = re.compile(r"<[^>]+>")

# Initiation gate. REQUIRED blocks an initiation; EXPECTED is the rest of the initiation output list.
# Source: Analyst Guidelines (Notion) sections 1, 6 and 7, plus any item with "req": 1 in checklist.json.
REQUIRED = ["q2", "q5", "q8", "s1", "s3", "c5", "a1", "a3", "i4"]
CALL_IDS = {"a1", "a2", "a3", "a5"}  # one bullet per call: <b>YYYY-MM-DD</b> · who · attended: analyst · link
EXPECTED = ["o1", "s2", "q1", "q6", "q9", "n2", "i2", "a2", "a4", "b1", "r1"]


def load_json_any(path):
    txt = open(path, encoding="utf-8").read()
    try:
        obj = json.loads(txt)
        return obj.get("data", obj) if isinstance(obj, dict) and "data" in obj and "id" in obj else obj
    except json.JSONDecodeError:
        pass
    for line in txt.splitlines():  # db_get as_file format
        i = line.find("{")
        if i < 0:
            continue
        try:
            o = json.loads(line[i:])
        except json.JSONDecodeError:
            continue
        return o.get("data", o)
    sys.exit(f"could not parse {path}")


def items(cl):
    out = []
    for s in cl["sections"]:
        for it in s["items"]:
            out.append(dict(it, sec=s["key"], sec_name=s["name"], tab=s.get("tab", "")))
    return out


def fold(cl, check):
    """Mirror the page's effCheck: a retired id counts toward its replacement when it ranks higher."""
    out = {k: dict(v) for k, v in check.items()}
    retired = []
    for old, new in (cl.get("merged") or {}).items():
        a = check.get(old)
        if not a:
            continue
        retired.append(old)
        b = out.get(new)
        if not b or RANK.get(a.get("s"), 0) > RANK.get(b.get("s"), 0):
            note = a.get("n", "")
            if b and b.get("n") and b.get("n") != note:
                note = (note + " · " if note else "") + b["n"]
            merged = dict(a, n=note)
            if b and b.get("a") and not a.get("a"):
                merged["a"] = b["a"]
            out[new] = merged
    for old in retired:
        out.pop(old, None)
    return out, retired


def score(cl, check):
    eff, retired = fold(cl, check)
    its = items(cl)
    ids = [i["id"] for i in its]
    req = list(dict.fromkeys([i["id"] for i in its if i.get("req")] + REQUIRED))
    st = lambda i: (eff.get(i) or {}).get("s", "todo")
    cnt = {k: 0 for k in STATUSES}
    for i in ids:
        cnt[st(i)] = cnt.get(st(i), 0) + 1
    pct = round(100 * (cnt["done"] + 0.5 * cnt["part"]) / max(1, len(ids) - cnt["na"]))
    secs = []
    for s in cl["sections"]:
        sc = [st(i["id"]) for i in s["items"]]
        secs.append({"key": s["key"], "name": s["name"], "done": sc.count("done"), "total": len(sc),
                     "todo": sc.count("todo"), "part": sc.count("part")})
    by_id = {i["id"]: i for i in its}
    gaps = [{"id": i, "item": by_id[i]["item"], "s": st(i), "how": by_id[i]["how"], "who": by_id[i]["who"],
             "required": i in req, "expected": i in EXPECTED}
            for i in ids if st(i) in ("todo", "part", "hum")]
    gaps.sort(key=lambda g: (not g["required"], not g["expected"], RANK[g["s"]]))
    init = {"required": [{"id": i, "item": by_id[i]["item"], "s": st(i)} for i in req if i in by_id],
            "expected": [{"id": i, "item": by_id[i]["item"], "s": st(i)} for i in EXPECTED if i in by_id]}
    init["ready"] = all(x["s"] in ("done", "na") for x in init["required"])
    unanswered = [i for i in ids if not (eff.get(i) or {}).get("a")]
    unknown = sorted(k for k in check if k not in ids and k not in (cl.get("merged") or {}))
    return {"items": len(ids), "pct": pct, "counts": cnt, "sections": secs, "gaps": gaps,
            "initiation": init, "unanswered": unanswered, "retired_present": retired, "unknown_ids": unknown}


def validate(cl, new):
    errs, warns = [], []
    its = {i["id"]: i for i in items(cl)}
    for k, v in new.items():
        if k not in its:
            errs.append(f"{k}: not a current checklist id")
            continue
        if not isinstance(v, dict):
            errs.append(f"{k}: must be an object")
            continue
        s = v.get("s")
        if s not in STATUSES:
            errs.append(f"{k}: status {s!r} not one of {sorted(STATUSES)}")
        a = v.get("a")
        if not isinstance(a, list) or not a:
            errs.append(f"{k}: 'a' must be a list of 1-2 bullets")
        else:
            if len(a) > 2 and k not in CALL_IDS:
                errs.append(f"{k}: {len(a)} bullets; the page shows 1-2 (call lists a1/a2/a3/a5 take one per call)")
            for t in a:
                bad = [m for m in ANY_TAG.findall(str(t)) if not ALLOWED_TAGS.fullmatch(m)]
                if bad:
                    errs.append(f"{k}: tags the page strips: {bad[:3]}")
                words = len(ANY_TAG.sub("", str(t)).split())
                if words > 45:
                    warns.append(f"{k}: bullet is {words} words; aim for 40 or fewer")
        d = v.get("d", "")
        if s in ("done", "part") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(d)):
            errs.append(f"{k}: done/partial needs an evidence date d=YYYY-MM-DD")
        elif d and str(d) > date.today().isoformat():
            errs.append(f"{k}: date {d} is in the future")
        if s in ("done", "part") and not v.get("n"):
            errs.append(f"{k}: done/partial needs a source note n")
        if s == "na" and not a:
            errs.append(f"{k}: n/a needs a one-line reason in 'a'")
        if v.get("t") not in (None, "", "sum", "th", "biz", "ind", "num", "mgmt", "ins", "dp"):
            warns.append(f"{k}: tab {v.get('t')!r} is not a Stocks-page tab")
    missing = [i for i in its if i not in new]
    if missing:
        warns.append(f"{len(missing)} items not in this write (kept as they are on the page): {missing[:12]}")
    return {"ok": not errs, "errors": errs, "warnings": warns}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["score", "fold", "validate"])
    p.add_argument("--checklist", required=True)
    p.add_argument("--doc")
    p.add_argument("--check")
    a = p.parse_args()
    cl = load_json_any(a.checklist)
    if a.cmd in ("score", "fold"):
        doc = load_json_any(a.doc) if a.doc else {}
        check = doc.get("check", doc) if isinstance(doc, dict) else {}
        res = score(cl, check) if a.cmd == "score" else dict(zip(("check", "retired"), fold(cl, check)))
    else:
        new = load_json_any(a.check)
        res = validate(cl, new.get("check", new))
    json.dump(res, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    main()
