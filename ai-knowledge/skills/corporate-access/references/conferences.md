# Conferences tab

The Conferences tab is backed by `ca_snapshot/conferences` (`{rows:[…], updated}`) and has four sub-tabs: **All conferences** (filters: upcoming/past, status, format, search, "universe names only"; click a row for venue, hotel, contact, team, company chips), **My conferences** (granted schedule, not granted with reason, requested-but-unanswered), **1x1 deadlines**, **By company** (which upcoming conferences each universe name attends, with request status and days since last spoke).

## Row shape (conf_src.json → scripts/build_conferences.py → out/conferences.json)
`{id, name, broker, start, end, city, venue, hotel, mode: In-person|Virtual|Hybrid, due (1x1 deadline ISO or null), due_note, status: Attending|Attended|Requests submitted|Invited|Declined, approx?, team[], contact, companies[ticker | {t,name}] or companies_file, submitted[{t,name?,who:PJ|RC|BA|AU|AM,pri?:"high"}], granted[{t,date,time,fmt,people,who}], not_granted[{t,reason}], pending, notes, src}`
The builder adds `u` (matching universe ticker) to every company and request and `n_universe`. Extend its ALIAS map when an Asia name or a local ticker does not match (e.g. 2330 → TSM, 285A → 285A JT).
Keep `conf_src.json` as the master between runs: read `ca_snapshot/conferences` back, edit rows, rebuild. `assets/conf_src_seed.json` is the 11/16 seed.

## Sources (each daily run, since last run)
1. **tech@srsfund.com** (`mailboxOwnerEmail`, `query:"conference 1x1"` and `query:"conference"`, page by cursor): broker conference invites. Take name, broker, dates, city, venue/hotel, 1x1 deadline ("1x1s DUE", "deadline", "requests due"), and the company list in the subject/summary. Read the body only for a new conference whose company list or deadline is not in the summary. Updates ("NEW ADDS", "UPDATED", "Recent Cancellations") add or remove companies on the existing row.
2. **Bobby's mailbox** (no folder): `query:"<conference name>"` for each conference with status other than Invited, plus `query:"schedule" conference` and `query:"1x1 requests"` since the last run. Look for:
   - Team submissions: replies from Poojan/Rebecca/Adish/Ashish/Bobby to the broker ("Please see my requests…", "Poojan: … Rebecca: …", "- high") → `submitted` (who = initials, pri).
   - Broker schedules ("SRS SCHEDULE", "Preliminary/Final Meeting Schedule", "Allocation notes") → `granted` rows (date, time, company, management, format, SRS attendee) and `not_granted` with the broker's reason. Status → Attending.
   - Declines ("doesn't seem worth the trip") → Declined.
   - Late offers ("would love to add … reply yes") → `pending`.
3. **Calendar**: conference holds or broker meeting invites in the next 90 days confirm attendance.
Granted meetings are merged into **Next 3 months** by `rollup.py` (reads `out/conferences.json`); build conferences before the rollup.

## Rules
- Sell-side conferences, broker-hosted CES/corporate days and Asia tours count. NDRs stay on Request now, not here. Expert-only events are kept but have no companies.
- Never RSVP, register or reply. Report deadlines within 7 days in the run summary.
- **Rolling window: 18 months back, 12 months forward.** `build_conferences.py` drops rows outside it (`window` is written to the doc). Past conferences you or the team attended get status `Attended`.
- Mark dates you inferred rather than read (`approx: true`, shown as ~) and replace them when the schedule or invite is read.

## Backfill to 18 months (until `meta.conf_backfill_to` is gone)
The 11/16 seed has full detail from Sep 2026 on, plus attended conferences found by a schedule search back to May 2025 (MS TMT Mar 26, Needham TMT May 26, Cantor Unlisted May 26, BofA Global Tech Jun 26, Jefferies Semis Aug 26, GS Communacopia Sep 26). Each run, take one more month going back from `meta.conf_backfill_to` (start 2026-09-01) toward 2025-05-17:
1. tech@: `query:"conference"` with no date (shared mailbox refuses query+date), page by cursor until results pass the month, keep invites inside the month.
2. Bobby's mailbox: `query:"schedule" conference` and `query:"1x1"` with `afterDateTime`/`beforeDateTime` = that month; read the schedule bodies of conferences attended (granted meetings, team, dates, city) and fix `approx` rows.
3. Granted meetings at past conferences also go into the contact log as company interactions (`src:"Conference schedule"`, `fmt` from the schedule), deduped against existing rows.
About 25–40k tokens per backfill month; ~16 runs. Drop `conf_backfill_to` when it passes 2025-05-17.

## Cost
tech@ conference search ~2 pages (~25k) on the first run, ~5k/day incremental; schedule searches ~3–6k; one or two bodies a week for new schedules (~3–8k each, some are 50k+ characters — save to file and slice with python).
