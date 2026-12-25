#!/usr/bin/env python3
"""Stock chart annotator: move decomposition, big-day scan and annotated chart.

Two passes:
  scan    prices + earnings dates -> decomposition and big-day candidates (scan.json)
  render  scan.json + events.json (+ revisions.csv) -> chart.png, waterfall.png, page.html

Inputs
  prices.csv     date,close,bench          adjusted closes, stock and benchmark, ~2y daily
  earnings.json  [{"date":"YYYY-MM-DD","timing":"bmo|amc|unknown","label":"Q2 FY25"}]
  events.json    [{"date","kind","title","numbers":[...],"bullets":[...],
                   "status":"explained|unexplained","searched":"..."}]
                 kind: earnings|guide|analyst_day|disclosure|mna|broker|peer|macro|other
  revisions.csv  date,<metric1>,<metric2>   consensus history, e.g. eps_fy1,eps_fy2,rev_ntm

Returns are daily log returns, so pieces add; summaries convert back to simple %.
Abnormal return = r - beta * r_bench, beta fitted on non-earnings days.
"""
import argparse, base64, html, io, json, math, sys
import numpy as np
import pandas as pd

# ---------------------------------------------------------------- scan

def load_prices(path):
    df = pd.read_csv(path, parse_dates=["date"]).sort_values("date").set_index("date")
    df["r"] = np.log(df["close"]).diff()
    df["rb"] = np.log(df["bench"]).diff() if "bench" in df else 0.0
    return df.dropna(subset=["r"])


def reaction_days(idx, d, timing):
    """Trading days that carry the market's reaction to a print on date d."""
    d = pd.Timestamp(d)
    after = idx[idx >= d]
    if len(after) == 0:
        return []
    first = after[0]
    nxt = idx[idx > d]
    if timing == "bmo":
        return [first]
    if timing == "amc":
        return [nxt[0]] if len(nxt) else []
    # unknown timing: report day and next day
    days = [first] + ([nxt[0]] if len(nxt) and nxt[0] != first else [])
    return days[:2]


def simple(x):
    return math.expm1(x) * 100


def scan(args):
    df = load_prices(args.prices)
    earnings = json.load(open(args.earnings))
    e_days = {}
    for e in earnings:
        for d in reaction_days(df.index, e["date"], e.get("timing", "unknown")):
            e_days[d] = e
    df["is_e"] = df.index.isin(list(e_days))

    ne = df[~df["is_e"]]
    var_b = ne["rb"].var()
    beta = float(ne["r"].cov(ne["rb"]) / var_b) if var_b and var_b > 0 else 1.0
    df["ab"] = df["r"] - beta * df["rb"]
    sigma = float(df.loc[~df["is_e"], "ab"].std())

    # per-print reactions
    prints = []
    for e in sorted(earnings, key=lambda x: x["date"]):
        days = reaction_days(df.index, e["date"], e.get("timing", "unknown"))
        if not days:
            continue
        sub = df.loc[days]
        prints.append({
            "date": e["date"], "label": e.get("label", ""), "timing": e.get("timing", "unknown"),
            "reaction_days": [d.strftime("%Y-%m-%d") for d in days],
            "ret_pct": round(simple(sub["r"].sum()), 2),
            "bench_pct": round(simple(sub["rb"].sum()), 2),
            "abn_pct": round(simple(sub["ab"].sum()), 2),
        })

    # segments: alternating between-earnings drift and earnings reactions
    segs, cur, cur_kind, start = [], 0.0, None, None
    for d, row in df.iterrows():
        kind = "earnings" if row["is_e"] else "between"
        if kind != cur_kind and cur_kind is not None:
            segs.append({"kind": cur_kind, "start": start, "end": prev, "log": cur})
            cur = 0.0
        if kind != cur_kind:
            start = d.strftime("%Y-%m-%d")
        cur += row["r"]; cur_kind = kind; prev = d.strftime("%Y-%m-%d")
    segs.append({"kind": cur_kind, "start": start, "end": prev, "log": cur})
    # merge the two days of an unknown-timing window already contiguous; label prints
    for s in segs:
        s["pct"] = round(simple(s["log"]), 2)
        if s["kind"] == "earnings":
            p = next((p for p in prints if s["start"] in p["reaction_days"]), None)
            s["label"] = p["label"] if p else ""
        s["log"] = round(s["log"], 6)

    tot, e_log, b_log = df["r"].sum(), df.loc[df["is_e"], "r"].sum(), df.loc[~df["is_e"], "r"].sum()
    ab_tot, ab_e = df["ab"].sum(), df.loc[df["is_e"], "ab"].sum()
    summary = {
        "start": df.index[0].strftime("%Y-%m-%d"), "end": df.index[-1].strftime("%Y-%m-%d"),
        "total_pct": round(simple(tot), 1), "bench_pct": round(simple(df["rb"].sum()), 1),
        "earnings_days_pct": round(simple(e_log), 1), "between_pct": round(simple(b_log), 1),
        "earnings_share_of_log_move": (round(e_log / tot * 100) if abs(tot) > 1e-9 and 0 <= e_log / tot <= 1.5 else None),
        "abnormal_total_pct": round(simple(ab_tot), 1),
        "abnormal_earnings_pct": round(simple(ab_e), 1),
        "abnormal_between_pct": round(simple(ab_tot - ab_e), 1),
        "n_earnings_days": int(df["is_e"].sum()), "n_days": int(len(df)),
        "beta": round(beta, 2), "sigma_abn_daily_pct": round(sigma * 100, 2),
    }

    # big non-earnings days: |abnormal| >= k sigma or >= floor, top N
    cand = df[~df["is_e"]].copy()
    cand["z"] = cand["ab"] / sigma
    thr = max(args.k * sigma, args.floor / 100)
    big = cand[cand["ab"].abs() >= thr].reindex(cand["ab"].abs().sort_values(ascending=False).index)
    big = big[big["ab"].abs() >= thr].head(args.top)
    big_days = [{
        "date": d.strftime("%Y-%m-%d"), "ret_pct": round(simple(r["r"]), 2),
        "bench_pct": round(simple(r["rb"]), 2), "abn_pct": round(simple(r["ab"]), 2),
        "z": round(r["z"], 1)} for d, r in big.sort_index().iterrows()]

    out = {"summary": summary, "prints": prints, "segments": segs, "big_days": big_days}
    json.dump(out, open(args.out, "w"), indent=1)
    print(json.dumps({"summary": summary, "n_prints": len(prints), "n_big_days": len(big_days)}, indent=1))

# ---------------------------------------------------------------- render

UP, DOWN, NEU, INK, GRID = "#1a9850", "#d73027", "#8c8c8c", "#222222", "#e6e6e6"


def fig_to_b64(fig):
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=160, bbox_inches="tight")
    return base64.b64encode(buf.getvalue()).decode()


def render(args):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates

    df = load_prices(args.prices)
    sc = json.load(open(args.scan))
    events = sorted(json.load(open(args.events)), key=lambda e: e["date"]) if args.events else []
    rev = pd.read_csv(args.revisions, parse_dates=["date"]).sort_values("date").set_index("date") if args.revisions else None
    S = sc["summary"]
    callouts = [e for e in events if e.get("status", "explained") == "explained"]
    unexpl = [e for e in events if e.get("status") == "unexplained"]
    for i, e in enumerate(callouts, 1):
        e["n"] = i

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#999",
                         "axes.spines.top": False, "axes.spines.right": False})
    has_rev = rev is not None and len(rev.columns)
    ratios = [5, 2, 2] if has_rev else [5, 2]
    fig, axes = plt.subplots(len(ratios), 1, figsize=(14, 9 if has_rev else 7.5), sharex=True,
                             gridspec_kw={"height_ratios": ratios, "hspace": 0.08})
    ax = axes[0]
    px = df["close"]
    ax.plot(px.index, px, color=INK, lw=1.4, label=args.ticker)
    if "bench" in df:
        rb = df["bench"] / df["bench"].iloc[0] * px.iloc[0]
        ax.plot(rb.index, rb, color=NEU, lw=0.9, ls="--", label=f"{args.bench} (rebased)")
    ax.set_yscale("log"); ax.grid(axis="y", color=GRID, lw=0.6)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.yaxis.set_major_locator(matplotlib.ticker.LogLocator(base=10, subs=[1, 1.5, 2, 3, 5, 7]))
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    lo, hi = min(px.min(), rb.min() if "bench" in df else px.min()), max(px.max(), rb.max() if "bench" in df else px.max())
    ax.set_ylim(lo * 0.80, hi * 1.22)  # headroom so callout markers stay inside the panel

    def px_at(d):
        d = pd.Timestamp(d); s = px[px.index >= d]
        return (s.index[0], s.iloc[0]) if len(s) else (px.index[-1], px.iloc[-1])

    # earnings prints: thin verticals, colored tick + abnormal move at top
    for p in sc["prints"]:
        d = pd.Timestamp(p["reaction_days"][-1]); c = UP if p["ret_pct"] >= 0 else DOWN
        ax.axvline(d, color=c, lw=0.7, alpha=0.35, zorder=0)
        ax.annotate(f"{p['label']}\n{p['ret_pct']:+.0f}%", (d, 1.0), xycoords=("data", "axes fraction"),
                    ha="center", va="bottom", fontsize=7, color=c, fontweight="bold")
    # numbered callouts
    for e in callouts:
        d, y = px_at(e["date"]); up = e.get("abn_pct", e.get("move_pct", 0)) >= 0
        c = UP if up else DOWN
        off = 1.10 if up else 0.90
        ax.annotate(str(e["n"]), (d, y), (d, y * off), ha="center", va="center", fontsize=8, color="white",
                    fontweight="bold", zorder=5,
                    bbox=dict(boxstyle="circle,pad=0.25", fc=c, ec="none"),
                    arrowprops=dict(arrowstyle="-", color=c, lw=0.8))
    # unexplained big days
    for e in unexpl:
        d, y = px_at(e["date"])
        ax.annotate("?", (d, y), (d, y * 0.88), ha="center", va="center", fontsize=8, color="white",
                    fontweight="bold", zorder=5, bbox=dict(boxstyle="circle,pad=0.25", fc=NEU, ec="none"),
                    arrowprops=dict(arrowstyle="-", color=NEU, lw=0.8))
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.set_title(f"{args.ticker}  {S['start']} to {S['end']}   total {S['total_pct']:+.0f}%  |  "
                 f"earnings days {S['earnings_days_pct']:+.0f}%  |  between {S['between_pct']:+.0f}%  |  "
                 f"{args.bench} {S['bench_pct']:+.0f}%", loc="left", fontsize=11, fontweight="bold", pad=26)

    i = 1
    if has_rev:
        a = axes[i]; i += 1
        cols = list(rev.columns)
        palette = ["#2c7fb8", "#7b3294", "#e08214", "#4d4d4d"]
        for j, col in enumerate(cols):
            s = rev[col].dropna(); s = (s / s.iloc[0] - 1) * 100
            a.plot(s.index, s, lw=1.2, color=palette[j % 4], label=col)
        a.axhline(0, color="#999", lw=0.6); a.grid(axis="y", color=GRID, lw=0.6)
        a.set_ylabel("consensus\n% chg", fontsize=8); a.legend(loc="upper left", frameon=False, fontsize=7, ncol=len(cols))
        for p in sc["prints"]:
            a.axvline(pd.Timestamp(p["reaction_days"][-1]), color="#bbb", lw=0.6, zorder=0)

    a = axes[i]
    cum_e = (df["r"].where(df.index.isin(pd.to_datetime([d for p in sc["prints"] for d in p["reaction_days"]])), 0)).cumsum()
    cum_t = df["r"].cumsum(); cum_b = cum_t - cum_e
    to_pct = lambda s: (np.exp(s) - 1) * 100
    a.plot(df.index, to_pct(cum_t), color=INK, lw=1.2, label="total")
    a.step(df.index, to_pct(cum_e), color="#2c7fb8", lw=1.2, where="post", label="earnings days")
    a.plot(df.index, to_pct(cum_b), color="#e08214", lw=1.2, label="between earnings")
    a.axhline(0, color="#999", lw=0.6); a.grid(axis="y", color=GRID, lw=0.6)
    a.set_ylabel("cumulative\nreturn %", fontsize=8); a.legend(loc="upper left", frameon=False, fontsize=7, ncol=3)
    a.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    a.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    fig.text(0.01, 0.005, f"Source: {args.source}. Earnings reaction = first full session after the print "
             f"(2 sessions when timing unknown). Abnormal = vs {args.bench}, beta {S['beta']}.",
             fontsize=7, color="#666")
    chart_b64 = fig_to_b64(fig); fig.savefig(args.png, dpi=160, bbox_inches="tight"); plt.close(fig)

    # waterfall: between / earnings segments in order
    segs = sc["segments"]
    fig2, ax2 = plt.subplots(figsize=(14, 3.6))
    level = 0.0; xs, labels = [], []
    for k, s in enumerate(segs):
        v = s["log"]; c = ("#2c7fb8" if v >= 0 else "#9ecae1") if s["kind"] == "earnings" else (UP if v >= 0 else DOWN)
        ax2.bar(k, v * 100, bottom=level * 100, color=c, width=0.7, alpha=0.9 if s["kind"] == "earnings" else 0.6)
        if abs(s["pct"]) >= 3:
            ax2.text(k, (level + max(v, 0)) * 100 + 0.8, f"{s['pct']:+.0f}%", ha="center", fontsize=7)
        level += v
        labels.append(s.get("label") or f"{s['start'][2:7]}" if s["kind"] == "earnings" else "")
    ax2.axhline(0, color="#999", lw=0.6); ax2.margins(y=0.15)
    ax2.set_xticks(range(len(segs))); ax2.set_xticklabels([s.get("label", "") if s["kind"] == "earnings" else "" for s in segs], fontsize=7, rotation=0)
    ax2.set_ylabel("log return pts"); ax2.grid(axis="y", color=GRID, lw=0.6)
    ax2.set_title("Move split: blue = earnings reactions, green/red = drift between prints", loc="left", fontsize=10, fontweight="bold", pad=14)
    wf_b64 = fig_to_b64(fig2); plt.close(fig2)

    # html
    esc = html.escape
    def card(e):
        mv = e.get("move_pct"); c = UP if e.get("abn_pct", mv or 0) >= 0 else DOWN
        nums = " &nbsp;|&nbsp; ".join(esc(x) for x in e.get("numbers", []))
        bl = "".join(f"<li>{esc(b)}</li>" for b in e.get("bullets", [])[:3])
        return (f"<div class='card'><div class='hd'><span class='n' style='background:{c}'>{e['n']}</span>"
                f"<b>{esc(e['date'])}</b> &middot; {esc(e['title'])} &middot; "
                f"<b style='color:{c}'>{mv:+.1f}%</b>"
                + (f" <span class='mut'>(abn {e['abn_pct']:+.1f}%)</span>" if e.get("abn_pct") is not None else "")
                + f"</div><div class='nums'>{nums}</div><ul>{bl}</ul></div>")
    pr_rows = "".join(
        f"<tr><td>{esc(p['date'])}</td><td>{esc(p['label'])}</td><td style='color:{UP if p['ret_pct']>=0 else DOWN}'>{p['ret_pct']:+.1f}%</td>"
        f"<td>{p['bench_pct']:+.1f}%</td><td><b>{p['abn_pct']:+.1f}%</b></td></tr>" for p in sc["prints"])
    un_rows = "".join(
        f"<tr><td>{esc(e['date'])}</td><td style='color:{UP if e.get('move_pct',0)>=0 else DOWN}'>{e.get('move_pct',0):+.1f}%</td>"
        f"<td>{e.get('bench_pct',0):+.1f}%</td><td>{e.get('abn_pct',0):+.1f}%</td><td class='mut'>{esc(e.get('searched',''))}</td></tr>"
        for e in unexpl) or "<tr><td colspan=5 class='mut'>None: every big day was traced to a cause.</td></tr>"
    S2 = S
    page = f"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>{esc(args.ticker)} chart annotator</title>
<style>body{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#222;max-width:1200px;margin:24px auto;padding:0 16px}}
h1{{font-size:20px;margin:0 0 4px}} h2{{font-size:15px;margin:28px 0 8px;border-bottom:1px solid #ddd;padding-bottom:4px}}
.kpis{{display:flex;gap:12px;flex-wrap:wrap;margin:12px 0}} .k{{border:1px solid #e3e3e3;border-radius:6px;padding:8px 12px;min-width:130px}}
.k .v{{font-size:20px;font-weight:700}} .k .l{{font-size:11px;color:#666}} img{{width:100%}}
.card{{border:1px solid #e3e3e3;border-radius:6px;padding:10px 12px;margin:8px 0}} .hd{{font-size:14px}}
.n{{display:inline-block;width:20px;height:20px;border-radius:50%;color:#fff;text-align:center;font-size:12px;line-height:20px;margin-right:6px}}
.nums{{font-family:SFMono-Regular,Menlo,Consolas,monospace;font-size:13px;margin:6px 0;color:#111}} ul{{margin:4px 0 0 18px;padding:0;font-size:13px}}
table{{border-collapse:collapse;font-size:13px;width:100%}} td,th{{border-bottom:1px solid #eee;padding:5px 8px;text-align:left}} th{{background:#fafafa}}
.mut{{color:#777}}</style></head><body>
<h1>{esc(args.ticker)}: two-year move, annotated</h1><div class='mut'>{S2['start']} to {S2['end']} &middot; generated {esc(args.asof)}</div>
<div class='kpis'>
<div class='k'><div class='v'>{S2['total_pct']:+.0f}%</div><div class='l'>Total return</div></div>
<div class='k'><div class='v'>{S2['earnings_days_pct']:+.0f}%</div><div class='l'>On {len(sc['prints'])} earnings reactions ({S2['n_earnings_days']} sessions)</div></div>
<div class='k'><div class='v'>{S2['between_pct']:+.0f}%</div><div class='l'>Between prints</div></div>
<div class='k'><div class='v'>{(str(S2['earnings_share_of_log_move']) + '%') if S2['earnings_share_of_log_move'] is not None else 'n/a'}</div><div class='l'>Share of move on earnings days</div></div>
<div class='k'><div class='v'>{S2['abnormal_total_pct']:+.0f}%</div><div class='l'>Vs {esc(args.bench)} (earnings {S2['abnormal_earnings_pct']:+.0f}%, between {S2['abnormal_between_pct']:+.0f}%)</div></div>
</div>
<img src='data:image/png;base64,{chart_b64}'>
<h2>What moved the stock</h2>{''.join(card(e) for e in callouts)}
<h2>Earnings day vs between</h2><img src='data:image/png;base64,{wf_b64}'>
<table><tr><th>Print</th><th>Quarter</th><th>Stock</th><th>{esc(args.bench)}</th><th>Abnormal</th></tr>{pr_rows}</table>
<h2>Big days we could not explain</h2>
<table><tr><th>Date</th><th>Stock</th><th>{esc(args.bench)}</th><th>Abnormal</th><th>Searched</th></tr>{un_rows}</table>
<p class='mut' style='font-size:11px;margin-top:24px'>Source: {esc(args.source)}. Returns are total-return adjusted closes; earnings/between split uses log returns so the pieces compound to the total. Abnormal = stock minus beta x {esc(args.bench)} (beta {S2['beta']}, fit on non-earnings days).</p>
</body></html>"""
    open(args.html, "w").write(page)
    print(json.dumps({"png": args.png, "html": args.html, "callouts": len(callouts), "unexplained": len(unexpl)}))


def main():
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan")
    s.add_argument("--prices", required=True); s.add_argument("--earnings", required=True)
    s.add_argument("--out", default="scan.json")
    s.add_argument("--k", type=float, default=2.5, help="big-day threshold in sigmas of abnormal return")
    s.add_argument("--floor", type=float, default=4.0, help="big-day minimum |abnormal| in %")
    s.add_argument("--top", type=int, default=15)
    r = sub.add_parser("render")
    r.add_argument("--prices", required=True); r.add_argument("--scan", required=True)
    r.add_argument("--events"); r.add_argument("--revisions")
    r.add_argument("--ticker", required=True); r.add_argument("--bench", default="SPY")
    r.add_argument("--asof", default=pd.Timestamp.today().strftime("%Y-%m-%d"))
    r.add_argument("--source", default="FactSet prices and consensus; Visible Alpha; company filings and transcripts (Quartr); AlphaSense")
    r.add_argument("--png", default="chart.png"); r.add_argument("--html", default="page.html")
    a = p.parse_args()
    scan(a) if a.cmd == "scan" else render(a)


if __name__ == "__main__":
    main()
