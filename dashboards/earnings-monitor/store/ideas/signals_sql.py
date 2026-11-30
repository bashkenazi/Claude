"""Write the weekly earnings-screen lens to meta_signals: top and bottom quintile of the blend only (decile = strength 3)."""
import json, sys
TODAY = sys.argv[1]; RUN = sys.argv[2]
rows = json.load(open(f'ranking_{TODAY}.json')); NOLONG = set(json.load(open('exclude_long.json'))['names'])
n = len(rows); f = lambda x, d=1: 'n/a' if x is None else f'{x:+.{d}f}'
vals = []
for i, r in enumerate(rows):          # sorted best first
    q = i / (n - 1)
    if 0.2 <= q <= 0.8 or r['n_prints'] < 6: continue
    d = 'positive' if q < 0.2 else 'negative'
    if d == 'positive' and r['fs'] in NOLONG: continue
    s = 3 if (q < 0.1 or q > 0.9) else 2
    note = (f"{r['name']} ({r['sub']}). Signal {r['sig']:+.1f}. Rev surprise {f(r['last_sur'])}% vs 8Q median {f(r['med8'])}% "
            f"({r['last_date']}); exp. next beat {f(r['pred'])}% (est. print {r['next']}); NTM EPS rev 12w {f((r['rev_eps12'] or 0)*100)}%, sales {f((r['rev_sales12'] or 0)*100)}%; "
            f"NTM P/E {f(r['pe_ntm'],0)}; 3M move {f(r['mom3'],0)}%; non-plan sellers {r['inp']['ins_sellers_np']}; sell-side tone {r['inp']['ev_sell']}.")
    vals.append(f"({RUN},'{TODAY}','{r['fs']}','screen','earnings-screen','blend_pctl',{round(r['combo']*100,1)},null,null,'pctl','{d}',{s},$m${note}$m$,'repo store/ideas/ranking_{TODAY}.json','{r['fs']}|screen|earnings-screen|{TODAY}')")
print("insert into public.meta_signals (run_id,as_of,ticker,signal_kind,source,metric,value,prior,change_pct,unit,direction,strength,note,link,dedupe_key) values\n" + ",\n".join(vals) + "\non conflict (dedupe_key) do nothing;")
print(len(vals), file=sys.stderr)
