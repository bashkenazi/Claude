#!/usr/bin/env python3
"""Recompute the Corporate Access store documents from the master contact log.

Usage: python3 rollup.py <workdir> [YYYY-MM-DD]

<workdir> must contain:
  universe.json   [{"ticker","name","sector","tier","ir_contact","ir_title","ir_email","ir_source"}]  (Companies DB)
  log.json        {"rows":[{"date","ticker","who","fmt","broker","src","via","kind":"c"|"a","note"}]}
                  (read back from the store, plus this run's new interactions appended; deduped here)
  upcoming.json   {"rows":[{"date","ticker","company","in_universe","people","format","broker","note","status"}]}
  people.json     (optional) {"rows":[{name,firm,type,coverage,coverage_src,email,aliases[],flag,notion}]}  contact registry
  people_corr_index.json (optional) {slug:{n,last}}  direct-email counts per person
  recs.json       {"rows":[{"ticker","event","broker","date","mgmt","format","mode":"Virtual"|"In-person","location","source","rsvp"}]}
Writes <workdir>/out/{meta,companies,analysts,recs,upcoming,log}.json ready for ArtifactData batch set.
"""
import json, os, re, sys, datetime as dt

wd = sys.argv[1]
today = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else dt.date.today()
L = lambda f: json.load(open(os.path.join(wd, f)))
uni = L("universe.json")
log = L("log.json")["rows"]
ups = L("upcoming.json")["rows"]
recs = L("recs.json")["rows"]

def where(mode="", location="", *extra):
    """Virtual | NY | Outside NY | TBD — Bobby attends all virtual, some NY, rarely outside NY (conferences aside)."""
    m = (mode or "").lower(); loc = (location or "").lower(); t = loc + " " + " ".join(x or "" for x in extra).lower()
    ny = re.search(r"\b(new york|nyc|manhattan|midtown|ny)\b", t)
    if "hybrid" in m and ny:
        return "NY"
    if "virtual" in m or re.search(r"\b(zoom|webinar|teams|webex|dial-in|virtual)\b", loc):
        return "Virtual"
    if ny:
        return "NY"
    return "Outside NY" if re.sub(r"[^a-z]", "", loc) else "TBD"
LOC_RANK = {"Virtual": 0, "NY": 1, "TBD": 2, "Outside NY": 3}

days = lambda s: (today - dt.date.fromisoformat(s[:10])).days

# dedupe: same kind + ticker (or analyst name) + date keeps the entry with the longest "who"
best = {}
for i in log:
    key = (i["kind"], i.get("ticker") or i["who"].split(" (")[0].split(";")[0].strip(), i["date"][:10])
    if key not in best or len(i.get("who", "")) > len(best[key].get("who", "")):
        best[key] = i
log = sorted(best.values(), key=lambda x: x["date"], reverse=True)
log = [i for i in log if days(i["date"]) <= 730]  # keep two years

companies = []
for c in uni:
    ints = [i for i in log if i["kind"] == "c" and i.get("ticker") == c["ticker"]]
    nxt = sorted(u["date"] for u in ups if u.get("ticker") == c["ticker"] and days(u["date"]) <= 0)
    last = ints[0] if ints else None
    companies.append(dict(
        id=c["ticker"], name=c["name"], ticker=c["ticker"], sector=c.get("sector"), tier=c.get("tier"),
        last=last["date"] if last else None, days=days(last["date"]) if last else None,
        who=last["who"] if last else "", fmt=last["fmt"] if last else "",
        broker=last.get("broker", "") if last else "", via=last.get("via", "") if last else "",
        n90=sum(days(i["date"]) <= 90 for i in ints), n365=sum(days(i["date"]) <= 365 for i in ints),
        next=nxt[0] if nxt else None,
        history=[{k: i.get(k, "") for k in ("date", "who", "fmt", "broker", "src", "via", "note")} for i in ints[:12]],
        ir_contact=c.get("ir_contact", ""), ir_title=c.get("ir_title", ""),
        ir_email=c.get("ir_email", ""), ir_source=c.get("ir_source", "")))
byt = {c["ticker"]: c for c in companies}

# people: sell-side analysts, tech specialists, buy-side and industry contacts
P = lambda f, d: json.load(open(os.path.join(wd, f))) if os.path.exists(os.path.join(wd, f)) else d
reg = P("people.json", {"rows": []})["rows"]
pidx = P("people_corr_index.json", {})
slug = lambda n: re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
look = {}
for r in reg:
    for n in [r["name"]] + r.get("aliases", []):
        look[n.lower()] = r
an = {}
for i in log:
    if i["kind"] != "a":
        continue
    m = re.match(r"([^(]*)(?:\(([^)]*)\))?", i["who"])
    names = [n.strip() for n in m.group(1).split(";") if n.strip()]
    title = m.group(2) or ""
    if names == ["Analyst"]:
        names = ["Analyst (%s)" % title]
    for n in names:
        r = look.get(n.lower(), {})
        key = r.get("name") or n
        an.setdefault(key, {"reg": r, "title": title, "broker": i.get("broker", ""), "v": []})["v"].append(dict(i, others=[x for x in names if x != n]))
for r in reg:
    an.setdefault(r["name"], {"reg": r, "title": "", "broker": r.get("firm", ""), "v": []})
analysts = []
for name, a in an.items():
    r, v, title = a["reg"], a["v"], a["title"]
    typ = r.get("type") or ("Tech specialist" if "specialist" in title.lower() else "Sell-side analyst")
    cov = r.get("coverage") or ("No direct coverage" if typ == "Tech specialist" else ("" if title.lower() in ("analyst", "analysts") else title))
    sl = slug(name); ci = pidx.get(sl, {})
    analysts.append(dict(name=name, slug=sl, firm=r.get("firm") or a["broker"], broker=r.get("firm") or a["broker"], type=typ,
        coverage=cov, coverage_src=r.get("coverage_src", "title" if title else ""), email=r.get("email", ""), flag=r.get("flag", ""),
        notion=r.get("notion", ""), last=v[0]["date"] if v else None, days=days(v[0]["date"]) if v else None,
        n90=sum(days(x["date"]) <= 90 for x in v), n365=sum(days(x["date"]) <= 365 for x in v),
        via=v[0].get("via", "") if v else "", topic=v[0].get("note", "") if v else "",
        corr_n=ci.get("n", 0), corr_last=ci.get("last"),
        history=[{"date": x["date"], "fmt": x["fmt"], "note": x.get("note", ""), "src": x["src"], "with": "; ".join(x["others"]), "via": x.get("via", "")} for x in v[:12]]))

out_recs = []
for r in recs:
    c = byt.get(r["ticker"])
    if not c:
        continue  # never recommend names outside the universe
    out_recs.append(dict(r, company=c["name"], tier=c["tier"], last=c["last"], days=c["days"], loc=r.get("loc") if r.get("loc") in LOC_RANK else where(r.get("mode", ""), r.get("location", ""), r.get("event", ""))))
# Bobby attends all virtual, some NY, rarely outside NY: rank by where first, then tier, staleness, date
out_recs.sort(key=lambda r: (LOC_RANK.get(r["loc"], 2), r.get("tier") or 9, -(r["days"] if r["days"] is not None else 9999), str(r.get("date"))))

# team meetings granted at conferences also count as booked
cf = os.path.join(wd, "out", "conferences.json")
if os.path.exists(cf):
    seen = {(u["date"][:10], u.get("ticker")) for u in ups}
    for c in json.load(open(cf))["rows"]:
        for g in c.get("granted", []):
            k = (g["date"], g.get("u") or g["t"])
            if k in seen:
                continue
            ups.append(dict(date=g["date"], ticker=k[1], location=c.get("city", ""), company=byt[k[1]]["name"] if k[1] in byt else g["t"], in_universe=k[1] in byt,
                            people=g.get("people", ""), format=g.get("fmt", "") + " · In-person", broker=c["broker"],
                            note=c["name"] + (" · " + g["time"] if g.get("time") else "") + (" · SRS: " + g["who"] if g.get("who") else ""), status="Confirmed"))
ups = [u for u in ups if days(u["date"]) <= 0 and days(u["date"]) >= -92]
for u in ups:
    u["loc"] = where(u.get("format", ""), u.get("location", ""), u.get("note", ""))
os.makedirs(os.path.join(wd, "out"), exist_ok=True)
W = lambda n, o: json.dump(o, open(os.path.join(wd, "out", n + ".json"), "w"))
W("meta", dict(last_run=today.isoformat(), universe=len(companies), interactions=len(log), **{k: v for k, v in (json.load(open(os.path.join(wd, "meta_extra.json"))) if os.path.exists(os.path.join(wd, "meta_extra.json")) else {}).items()}))
W("companies", {"rows": companies}); W("analysts", {"rows": analysts}); W("recs", {"rows": out_recs})
W("upcoming", {"rows": sorted(ups, key=lambda u: u["date"])}); W("log", {"rows": log})
print(json.dumps(dict(companies=len(companies), spoke_90d=sum(1 for c in companies if c["days"] is not None and c["days"] <= 90),
    never=sum(1 for c in companies if c["last"] is None), analysts=len(analysts), recs=len(out_recs), upcoming=len(ups), log=len(log))))
