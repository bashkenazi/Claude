# Store and artifact

**Where it lives:** the "Corporate access" tab of **Bobby Tech Daily** — https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc (`#corpaccess`). Tech Daily is a large page other routines republish (Tech Daily refresh, 13F tracker); never rebuild or overwrite it.
- Data: Tech Daily's `db`, collections `ca_snapshot`, `ca_correspondence`, `ca_people_corr`. Routine runs only write these with `ArtifactData` (url = Tech Daily); they never publish.
- Code: `assets/corporate-access.html` is the source page (it can still be previewed standalone with a mocked `claude.use`). `python3 scripts/build_tab.py <skill_dir> <out>/corporate-access-tab.js` wraps it for Tech Daily: shadow-root styles (isolated from Tech Daily), Tech Daily fonts and theme, `ca_*` collection names, its own `#corpaccess` routing and nav link (it inserts them if missing).
- Hook in Tech Daily's HTML (added 2026-11-20): nav link `<a href="#corpaccess">Corporate access</a>` after "Prep & calendar", `<div class="view" data-view="corpaccess" id="v-corpaccess"></div>`, `'corpaccess'` in the router's `VIEWS` list, and `<script src="corporate-access-tab.js"></script>` before `</body>`. The script alone is enough (it installs the link and view and routes itself); the other three keep Tech Daily's own router happy.

### Changing the tab
1. Edit `assets/corporate-access.html`, test it, run `build_tab.py`.
2. `Artifact read` Tech Daily (saves the live page to a file). If the read copy still has the `corporate-access-tab.js` script line, publish that saved file unchanged with `url` = Tech Daily and `files: {"corporate-access-tab.js": <built file>}`; if the line is missing (a Tech Daily rebuild dropped it), add it back first. On a refused publish, merge the newer live version and retry; never resend stale content.
3. Tell Bobby if the hook had been dropped, so the Tech Daily refresh can be told to keep it.

The page subscribes to the six documents below plus `ca_snapshot/corr_index` in collection `ca_snapshot`. Every run rewrites all six with `ArtifactData batch` (`op:"set"`, `file_path` from `scripts/rollup.py` output, `if_version` = version from the read in step 1).

| doc | shape |
|---|---|
| `ca_snapshot/meta` | `{last_run, universe, interactions, backfill_calendar_to?}` |
| `ca_snapshot/companies` | `{rows:[{id,name,ticker,sector,tier,last,days,who,fmt,broker,via,n90,n365,next,history[],ir_contact,ir_title,ir_email,ir_source}]}` |
| `ca_snapshot/analysts` | `{rows:[{name,slug,firm,type,coverage,coverage_src,email,flag,notion,last,days,n90,n365,via,topic,corr_n,corr_last,history[]}]}` (built by rollup from log + `people.json`) |
| `ca_snapshot/conferences` | conference rows; see `conferences.md` |
| `ca_snapshot/people` | contact registry + `corr_index`; see `people.md` (not rendered directly) |
| `ca_people_corr/<slug>` | direct emails with one person, loaded when the row is opened |
| `ca_snapshot/recs` | `{rows:[{ticker,company,tier,event,broker,date,mgmt,format,mode,location,loc,source,rsvp,last,days}]}` — `loc` = Virtual/NY/Outside NY/TBD |
| `ca_snapshot/upcoming` | `{rows:[{date,ticker,company,in_universe,people,format,location,loc,broker,note,status}]}` — set `location` from the calendar event; `loc` is computed |
| `ca_snapshot/log` | `{rows:[{date,ticker,who,fmt,broker,src,via,kind:"c"|"a",note}]}` — **master record of every contact**; two years kept |

`ca_snapshot/log` is the source of truth between runs. Each run: read it back, append the new interactions found, and let `rollup.py` dedupe and recompute everything else. `who` is "Name (Title); Name2 (Title)". `fmt` is "1x1|Group|NDR|Fireside|Callback|Conference · Virtual|In-person". `via` is team initials (AM, PJ, RC, AU) when a team member's note is the source.

## Rollup workflow per run
1. `ArtifactData list collection:"ca_snapshot" out_dir:<wd>/prev` → note each version.
2. Write `<wd>/universe.json` from the Companies DB SQL (include IR columns), `<wd>/log.json` = prev log rows + new rows, `<wd>/upcoming.json` (rebuilt from the calendar each run), `<wd>/recs.json` (prev recs still in the future and ≤14 days old + today's new ones, deduped on ticker+event+date).
3. Write `<wd>/meta_extra.json` with `{est_tokens, token_history, backfill_calendar_to}` (carry prev values forward; drop `backfill_calendar_to` once done), then `python3 -I <skill>/scripts/rollup.py <wd>` → `<wd>/out/*.json`.
4. One `ArtifactData batch` of six `set` writes with `if_version`.

## Calendar history backfill
The first run (2026-11-16) loaded calendar history only for Aug 18–Sep 8 and Nov 12–16 (the calendar is ~180 events/month, mostly noise). `meta.backfill_calendar_to` tracks progress: each daily run also pages one extra 3-week block of past calendar (query `IR`, then `*` if needed) moving back toward 2026-05-16, appending company/analyst meetings to the log, until it reaches that date; then drop the field.
