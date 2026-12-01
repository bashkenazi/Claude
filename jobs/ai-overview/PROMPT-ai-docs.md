DRAFT, not scheduled. Proposed daily routine "AI tab docs refresh", weekdays after the 7:25 ET Twitter Digest and
before the 9:20 ET Tech Daily refresh. Needs connectors: Supabase, Notion, AlphaSense (Mondays only), and the
ArtifactData tool.

---

Refresh the AI view documents of Bobby Tech Daily (https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc, page database
collection `ai`). Today is the run date. Be precise: never retype or round a number a source gave.

1. Load tools: `select:ArtifactData,mcp__Supabase__execute_sql` (and the Notion search/fetch tools). If Supabase or
   ArtifactData is missing, stop and report which.
2. Read `ai/dc_tracker`, `ai/gpu_market`, `ai/token_demand`, `ai/dc_outlook` with ArtifactData `get`; note each
   document's `version` and `as_of`.
3. New evidence since each document's `as_of`: Supabase project `hftouzahniiwigcchvje`, `research_evidence` joined to
   `research`, `created_at > as_of`, using the area rules in `jobs/ai-overview/sql/extract_ai_evidence.sql`
   (area `build` for dc_tracker and dc_outlook, `pricing` for gpu_market, `demand` for token_demand). Also read the
   latest Grok pages "AI Politics Tracker", "AI Build & Financing Sweep" and "GPU Rental Digest" in Notion, including
   Archived.
4. Update only from that evidence, keeping each document's existing fields and style:
   - `dc_tracker`: add `projects` rows for site-level events with a size (date, project, owner, state, mw, status,
     dir, year, event, view, src with SB ids); add `policy` rows for dated hearings and votes; recompute the 2027 and
     2028 delayed shares against `us_base` and rewrite `view` in two to four sentences.
   - `gpu_market`: add `prices` rows (dated quotes with term and source) and `events` rows; rewrite `view`.
   - `token_demand`: add `rows` for new company or third-party token-volume, growth or pricing statements; rewrite
     `view`.
   - `dc_outlook`: append to `changes` only; leave scenarios, bridge and forecast to a human-reviewed rebuild.
   Set `as_of` to today. Every new row cites its source and SB id. If there is no new evidence, change only `as_of`
   and say so.
5. Write each document with ArtifactData `update`, pinned with `if_version` to the version read in step 2. On a
   version conflict, re-read and redo that document only. Never touch `ai/dc_capacity` or `ai/apps_signals` (other
   routines own them).
6. Mondays: refresh `ai/bank_forecasts` by the method written in its `method` field (AlphaSense GenSearch with
   citations), changing only figures a cited source updated.
7. Report: per document, rows added, the new `view` text, and anything skipped and why.
