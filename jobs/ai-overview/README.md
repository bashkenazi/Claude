# AI overview (Bobby Tech Daily › AI tab redesign)

Prototype of the restructured AI tab: one screen of what changed in the last 24 hours, a scorecard per area of the
thesis, and one dashboard per area (demand, compute pricing, chips and supply chain, data centers, financing,
export controls). Every line carries its source and date; read state is tracked per person.

- Prototype page: https://claude.ai/artifact/UtPBvc5GqUbGFQjuH2tucC (snapshot, data as of 2026-12-01 12:00 UTC)
- Live dashboard it will replace the AI tab of: https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc

## Data

| Input | Where it comes from | Saved to |
|---|---|---|
| AI view documents (`dc_tracker`, `dc_capacity`, `dc_outlook`, `token_demand`, `gpu_market`, `apps_signals`, `cheat_sheet`, `bank_forecasts`) | Tech Daily page database, collection `ai` (ArtifactData `list`) | `data/pagedb/ai/*.json` |
| 30 days of AI datapoints | Supabase `hftouzahniiwigcchvje`, `research_evidence` joined to `research`, classified into areas by `sql/extract_ai_evidence.sql` (run with `:offset` = 0, 800, 1600, 2400) | `data/dp30.json` (one array of rows) |

`data/` and `out/` are not committed; rebuild them from the sources above.

## Build and publish

1. `python3 -I build.py` writes `out/data.json` (overview, summaries, dashboards) and `out/dp.json` (datapoint explorer).
2. Publish `page/index.html` with `data.json` and `dp.json` beside it, capabilities `{db: {}, user: {}}`.

## What is computed and what is written

- **Computed:** impact score per datapoint (size of the GW/$/% figure, source tier, confidence, core-name bump; mixed
  reads count 60%), impact-weighted balance per area (24h, 7d, 30d), the GW ledger (tracker events, DC capacity
  status changes in the window, hand-tagged site events from the last 24h), OpenRouter ex-Tencent series, source dates.
- **Written (marked AUTHORED in `build.py`):** the headline call, area summaries and statuses, the 20-item ranking of the
  last 24 hours, the token-growth table, supply segment reads, power-supplier lines. In the live version a morning
  routine writes these.

## Read tracking

"Mark read" state is stored per viewer in the page database at `data/users/<viewer id>/ai_read` (field `r`, a map of
item key → timestamp, 0 = unread), private to that viewer, with browser storage as fallback. Keys: `dp:<SB id>`,
`top:<SB ids>`, `sum:<area>:<text hash>`, `pw:<text hash>`; a summary whose text changes shows as unread again.

## Known gaps

- Six AI documents had no routine refreshing them (dc_tracker, token_demand, gpu_market from Nov 26; dc_outlook Nov 22;
  cheat_sheet Nov 20; bank_forecasts Nov 16). Draft routine: [`PROMPT-ai-docs.md`](PROMPT-ai-docs.md), not yet scheduled.
- Area assignment is keyword-based; the chips and supply-chain area still carries some misfiled rows.
- Financing and export controls have no time series yet.
