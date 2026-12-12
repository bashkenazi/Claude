# Weekly earnings-screen lens (input to meta-scout)

Since 2026-11-30 this is an INPUT, not an idea list (Bobby): it no longer publishes its own Notion page or picks.
Each Monday it ranks the Tier 1-2 Stocks universe and writes the top and bottom quintile of the blend to Supabase
meta_signals (signal_kind screen, source earnings-screen, metric blend_pctl, direction positive/negative, strength 3 = top/bottom decile,
dedupe_key fs|screen|earnings-screen|date) via signals_sql.py, inside a meta_runs row (skill earnings-screen, status running then ok).
meta-scout (Thursday) is the only place long/short ideas surface, and only when 2+ independent inputs agree.
ledger.json and ranking_YYYY-MM-DD.json are still saved so the lens can be scored.

Pipeline: build_inputs.py (spilled FactSet / Insider Score outputs to working files) -> signal_score/panel.py (TODAY patched; evidence
features aggregated in Supabase) -> signal_score/snap_today.py -> beat_model/panel_rb.py and score_next.py (TODAY patched) -> rank.py -> signals_sql.py.

Ranking (percentile blend):
- 50% Signal score (store/signal_score: revenue surprise, non-plan insider selling, earnings yield, crowding, volatility)
- 25% fresh beat: latest revenue surprise minus the company's median of the prior 8 (post-earnings drift)
- 25% expected next-quarter beat (store/beat_model)
Longs = top of blend, shorts = bottom; skip names with fewer than 6 prints of history; at most one per subsector;
skip anything in ledger.json from the last 8 weeks.
Red flags on longs are a judgment call (Bobby 2026-11-30): names in exclude_long.json (ones he stays away from) are skipped as longs. For other longs, check Canary fraud/accounting flags and state the issue in the write-up; numerous accounting and governance flags make a weak long, a single accounting question (e.g. NVDA) does not.
Note: build_inputs.py names the spilled tool-output files of the 2026-11-30 run; map each new run's files by metric/periodicity before running it. ev_feats.sql computes the evidence inputs in Supabase.
