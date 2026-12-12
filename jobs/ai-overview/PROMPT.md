Run the daily AI tab refresh for Bobby Tech Daily (job: `jobs/ai-overview` in this repo; work from that folder).
Run date = now, UTC (ASOF, `YYYY-MM-DDTHH:MM`). Be precise: never retype or round a number a tool returned, and
never invent a number, a source or a date. Every sentence you write cites its source (firm or document) and, where it
comes from Supabase, its SB id.

Page: https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc (page database via ArtifactData with this url).
Write ONLY these page-database docs: `ai/dc_tracker`, `ai/gpu_market`, `ai/token_demand`, `ai/dc_outlook` (append to
`changes` only), `ai/bank_forecasts` (Mondays), `ai/overview`, and `ai_dp/*`. Never touch `ai/dc_capacity`,
`ai/apps_signals` or any other collection, never republish the page, never write to Supabase, Notion or any
scheduled task. Pin every write to an existing doc with `if_version` from your read; on a version conflict re-read
and redo that doc once.

0. Tools, one ToolSearch call: `select:ArtifactData,mcp__Supabase__execute_sql,mcp__Notion__notion-search,mcp__Notion__notion-fetch`
   (Mondays add `mcp__SRS_MCP__alphasense_genai`). If ArtifactData or Supabase is missing, stop and say which.

A. REFRESH THE AI VIEW DOCS
1. ArtifactData `list` collection `ai` with `out_dir` = `data/pagedb` (gives `data/pagedb/ai/*.json` and each version).
2. New evidence since each doc's `as_of`: run `sql/extract_ai_evidence.sql` in Supabase project `hftouzahniiwigcchvje`
   with `:offset` = 0, 800, 1600, 2400 (stop when a page returns fewer than 800 rows). Large results are saved to
   files: parse them in Python into one array `data/dp30.json` (rows keep the query's columns). Area `build` feeds
   dc_tracker/dc_outlook, `pricing` feeds gpu_market, `demand` feeds token_demand. Also read the newest Grok pages
   "AI Politics Tracker", "AI Build & Financing Sweep" and "GPU Rental Digest" under Notion "Anthropic Output"
   (2d0c595f4910838a82bf0110e2694937) or its "Archived" child (eaac595f4910839e9ddc8172773b9b33).
3. Update, keeping each doc's fields and style:
   - `dc_tracker`: new `projects` rows for site-level events with a size (date, project, owner, state, mw, status,
     dir 1/-1/-2, year, event, view, src with SB ids); new `policy` rows for dated hearings and votes; recompute the
     2027 and 2028 delayed shares against `us_base` and rewrite `view` (2–4 sentences).
   - `gpu_market`: new `prices` rows (dated quotes: gpu, term, price, change, signal looser/tighter, src) and `events`
     rows; rewrite `view`.
   - `token_demand`: new `rows` for token-volume, token-growth or token-pricing statements; rewrite `view`.
   - `dc_outlook`: append to `changes` only.
   - Mondays: `bank_forecasts` by the method in its `method` field (AlphaSense GenSearch with citations); change only
     figures a cited source updated.
   Set `as_of` to today on each doc you checked, even with no new evidence (then change nothing else). Write with
   ArtifactData `update` + `if_version`.

B. BUILD THE AI OVERVIEW
4. Re-run step 1's `list` (the docs you just wrote) so `data/pagedb/ai/` is current.
5. Write `out/authored.json`. Start from yesterday's text: ArtifactData `get` `ai/overview` and keep each item below
   unchanged unless the last ~26 hours of datapoints (rows in `data/dp30.json` with t >= ASOF − 26h) or today's doc
   updates change it. Keys (see `build.py`, "authored overrides"):
   - `top`: up to 20 items, most important first, each {p: area id (demand|pricing|supply|build|finance|policy),
     imp: pos|neg|mix, w: 1–3 importance, t: one plain sentence with the numbers, s: source names, ids: [SB ids]}.
     Merge rows that report the same fact. Only rows from the window.
   - `call`: 2–3 items [sentence, source]: the headline read of the day.
   - `areas`: per area id {status: supports|weakens|mixed, metric, metric_l, line, src, summary: [[sentence, source]],
     watch}. 3–5 summary sentences; each source names the firm/document and SB ids or a dated view.
   - `demand_read` ([[sentence, source]]), `demand_table` (rows {co, stmt, g, d, src, st}: the latest token-growth
     statement per company), `supply` ({segment: {imp, t, src}}), `power` ([[sentence, source, imp]]),
     `area_override` ({SB id: area} for rows the keyword rules misfile), `calendar_add` ([[date, where, what, source]]).
6. Run: `ASOF=<ASOF> python3 -I build.py`. It must print `undated: []` (otherwise fix the source strings) and write
   `out/pagedb/ai_overview.json` and `out/pagedb/ai_dp/*.json`.
7. Write with ArtifactData `batch` (≤ 50 writes, ≤ ~900 KB per call; split if needed):
   - `set` `ai/overview` from `out/pagedb/ai_overview.json` with `if_version`;
   - `set` `ai_dp/<file name>` for every file in `out/pagedb/ai_dp/` dated today or yesterday (pin with `if_version`
     when the doc exists);
   - `delete` `ai_dp/*` docs older than 31 days (list the collection first; pin each delete).

Finish with a short phone summary: first line "AI tab: ran OK · N datapoints in 24h · docs updated: …" (or FAILED and
why), then the top 5 items as one line each, then https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc#ai
