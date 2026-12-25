# Analysts & contacts (sell-side, tech specialists, buy-side, industry)

Goal 3 is relationships with analysts. The Analysts & contacts tab covers everyone Bobby talks to who is not company management: sell-side analysts, tech/TMT specialists, buy-side peers, independent research and industry contacts.

## Registry: `ca_snapshot/people`
`{rows:[{name, firm, type, coverage, coverage_src, email, aliases[], flag, notion}], corr_index:{slug:{n,last}}, updated}`
- `type`: `Sell-side analyst` · `Tech specialist` · `Buy-side` · `Industry contact` · `Independent research` · `Unclassified`.
- **Tech specialists have no direct coverage.** Coverage is always "No direct coverage (…specialist)". Never infer a coverage list from the names they mention.
- `coverage` for sell-side: from Bobby's call notes / the team's subject line ("JPM PCB/CCL call") first (`coverage_src: calls`); otherwise the analyst's published coverage (`known`, shown on the page as "public coverage"). Unnamed analysts ("Analyst (STX)") take the ticker.
- `aliases` fix spellings in notes (e.g. "Brent Hill" → Brent Thill, "Barnes Huap" → Barnes Hauptfuhrer).
- `flag` marks people whose firm/type could not be confirmed (Hitesh Shah, Sheetal Sharma as of 11/16): leave Unclassified until Bobby says.
- Co-attendees (e.g. Gavin Zhang with Andy Staffman) get their own registry row with the same type.
- Write `people.json` = registry (+ new people) into the workdir before `rollup.py`; it joins log rows to the registry by name/alias and writes `out/analysts.json` (`type, coverage, email, topic, corr_n, history[{date,fmt,note,src,with,via}]`). Then write `ca_snapshot/people` with the registry and `corr_index`.

## Source: Notion Communication DB
`collection://349a8833-33de-818a-99ce-000b830a0468`, one page per person. Content lives inside **toggles** (dated "2026-09-09", "10.8.26", "Old Conversations"), bullet blocks starting with a date, sub-pages ("Calls" → "4.21.26", "Turion 10.26.26"), and legacy meeting-notes blocks with AI summaries (`<meeting-notes … date start=…>`). Fetch every page in full, then fetch each sub-page. Each dated block = one interaction: append a log row `{kind:"a", who:"Name (title)", broker:firm, fmt, note:"tickers + one-line topics", src:"Notion Communication"}`. Undated blocks: use the page's `createdTime` month only if the text gives a month ("Feb 25" → 2025-02-01, note "day not recorded").
- Skip personal-only pages (drivers, restaurants, family announcements) and internal SRS staff (Ade, Adish). Never copy family, health or other personal details into the store; only business topics.
- Incremental runs: SQL the DB for pages with `page_last_edited_at` since the last run (fetch returns it) and re-read only those.

## Direct emails: by exact address, never by domain
Domains are useless for people (one bank domain carries thousands of research blasts). Search Bobby's own mailbox by the person's exact address:
1. Outbound: `recipient:"<email>"`, no folder, `limit:10` (incremental: add `afterDateTime`). **Keep only hits whose sender is Bobby** (`bobby.ashkenazi@…` or `/O=EXCHANGELABS…`). The index also returns the person's own blasts on a recipient search; drop them.
2. Inbound: `sender:"<email>"` with `afterDateTime`. Keep only replies/threads ("RE:"/"Re:" to something Bobby sent, or a summary addressed to Bobby by name). Daily specialist notes ("MS TMT 11.16", "Klein's Quick Tech Bytes", "THREE THINGS TO KNOW") are distributions: exclude.
3. Classify `substantive | relationship | scheduling` as in correspondence.md. Store `ca_people_corr/<slug>` `{rows:[{date,dir,subject,kind,body,src}]}`, newest first; update `corr_index`.

### Finding an address (once per person)
`outlook_email_search sender:"<Full Name>" limit:1` (~1k tokens on a miss). Works for specialists and buy-side peers who email Bobby directly (found: Thomas.Wigg@morganstanley.com, Jordan.Klein@mizuhogroup.com, nara.kim@citi.com, JRangwalla@coatue.com, mmonness@mchny.com). Most sell-side analysts' research arrives through distribution platforms, so a name search misses them; then try a calendar invite attendee list, or leave `email` blank. Try each person at most once a week; never guess an address from a naming pattern. If Bobby gives an address, store it.

## Cost
- Address lookup: ~1k per miss, ~2k per hit; one pass over ~45 people ≈ 60k (done 11/16 for the main names).
- Daily email-ID pass: ~1–1.5k per person with an address (two searches, mostly empty); specialists who blast daily add ~1–2k each. ≈ 10–15k/day today (5 addresses + Notion check), ~40–60k/day at 30–40 addresses.
- Notion Communication incremental: ~3–8k/day (only pages edited since last run).
