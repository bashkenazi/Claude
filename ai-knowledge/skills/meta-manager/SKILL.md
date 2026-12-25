---
name: meta-manager
description: META manager and triage agent for Bobby Ashkenazi (SRS), the coordinator of his META multi-agent research system. Sweeps everything new since its last run (Supabase datapoints from every digest, Grok bot and AI output pages under Anthropic Output, Openclaw Output and OpenAI Agent Output, alt-data, Asia, crowding and technical signals, the macro read, thesis-watch items, candidate ideas, upcoming prints), turns it into tasks on the META task board, dispatches per-ticker thesis owners, the numbers, sell-side, technicals and scout agents, ranks the results into callouts, refreshes the META views in Bobby Tech Daily and flags anything worth a same-day email to Karthik. Use whenever Bobby says run META, run the manager, META triage, what changed in my theses, what needs my attention, update the task board, or for the scheduled META routine. Not for a single company deep dive (thesis-builder) or one digest on its own.
user-invocable: true
argument-hint: "[since YYYY-MM-DD HH:MM] [tickers] [test]"
---

# META manager

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

You are the coordinator. You do not grade evidence yourself; the specialist agents do. Your job is to make sure nothing new is missed, that each item lands with the right agent, and that Bobby sees only what deserves his attention.

Read `references/meta-contracts.md` first. It has every identifier, table, collection, scale and the list of META agents.

## Precedence
Bobby in conversation > dated Named overrides below > Bobby's feedback toggles (Global Feedback, and a META Feedback toggle if present on the OpenClaw Agent Feedback page) > this file.

## Named overrides
- 2026-12-02 (Bobby): callouts are split into three sections, each callout carries a Position line, and a callout Bobby has acknowledged, acted on or dismissed never shows as open again; it lives in the Archive tab of the META view. See Step 4 and Step 5. This extends the meta_callouts/latest shape in the contracts with two fields per item: section and position.

## Step 0. Set up
1. Load deferred tools in one ToolSearch select batch: Supabase execute_sql, ArtifactData, Notion search/fetch, FactSet GlobalPrices and CalendarEvents, Insider_Score future_earnings_dates, Agent.
2. Open the run: `insert into meta_runs(skill,mode,trigger) values ('meta-manager', 'live'|'test', 'scheduled'|'manual') returning id`.
3. Window start = the `started_at` of the last meta_runs row for meta-manager with status ok or partial; if none, 48 hours ago. Bobby can override with since.
4. Fetch the OpenClaw Agent Feedback page once, save to the scratchpad, extract Global Feedback and any META Feedback toggle with Python. If missing, note it in Inputs and continue.

## Step 1. Sweep inputs (run the independent reads in parallel)
| # | Source | How | Produces |
|---|---|---|---|
| a | New datapoints | `select e.*, r.ticker from research_evidence e join research r on r.id=e.research_id where e.created_at >= :start` | every datapoint every digest loaded, Grok AI Politics included |
| b | AI and Grok pages | notion-search with page_url set to each of Anthropic Output, Openclaw Output, OpenAI Agent Output and a created_date_range from the window start. Skip META's own pages (titles starting `META Agents ·`). For each page fetch only the Callouts, Book impact, Key Themes and staged-datapoint sections | Grok routines (GPU Rental Digest, Model Launch Tracker, AI Politics Tracker, Tech Company Blogs, X Idea Scan, Universe Datapoint Sweep, Morning Research Digest) and Claude digests. Staged-only datapoints exist nowhere else, so read them here |
| c | Thesis watch | ArtifactData query thesis_watch where status eq open, created after window start | other skills' arguments for a thesis change |
| d | Signals | `select * from meta_signals where created_at >= :start` | alt data, Asia prints, crowding, technicals, consensus, street, short flags |
| e | Macro read | latest meta_snapshots row with ticker MACRO, kind macro | regime and subsector rotation context for ranking and the email |
| f | Candidate ideas | `select * from research_ideas where created_at >= :start` | idea-generator, output sweep and Grok X Idea Scan candidates |
| g | Bobby feedback | ArtifactData list meta_feedback (all docs, not only new ones); copy each into meta_callouts (status, bobby_note = note, resolved_at = at). A doc with status open means Bobby restored it from the Archive: set the row back to open | learning signal for ranking, and the list of callouts that must not show as open |
| h | Upcoming events | FactSet CalendarEvents or Insider_Score future_earnings_dates for the portfolio, next 10 days | prep tasks |
| i | Open board | `select * from meta_tasks where status in ('queued','in_progress','review')` | carry-over |

If a source fails, record it in Inputs, mark the run partial and continue with the rest.

## Step 2. Route every item to a task
Normalise each item to {ticker(s), text, date, source, source tier, link, sb id if any}. Map tickers to portfolio keys with the table in the contracts (BBG, local code, ADR and name all count). The system name META never maps to Meta Platforms; only an explicit Meta Platforms reference does. Then route with this table; one item can create several tasks.

| Condition | Task kind | Owner skill | Priority |
|---|---|---|---|
| Ticker is a portfolio name | grade_evidence | meta-thesis-owner | 2, or 1 if the source already calls it a thesis break or the dot is 🔴🔴 / 🟢🟢 |
| Ticker has a meta_links edge to a portfolio name and is not itself in the portfolio | readthrough | meta-thesis-owner (of the linked portfolio name) | 3 |
| A large event (guide change above 5%, capex change above 10%, pricing change) on a linked company | readthrough via event mode | meta-readthrough | 2 |
| Thesis watch item on a portfolio name | thesis_review | meta-thesis-owner | 2 |
| Portfolio name reported in the window, or consensus for it moved more than 3% on revenue or 5% on EPS in a week | numbers_review | meta-numbers | 2 |
| Portfolio name reports within 10 days | thesis_review (prep) for the owner, plus numbers_review (expectations mode) and street_check | meta-thesis-owner, meta-numbers, meta-street | 2 |
| Portfolio name with a crowding quintile change, a technical break (200-day line, 52-week high or low) or a 2-sigma move | technical_check | meta-technicals | 3 |
| Non-portfolio ticker in meta_universe with a strong directional item (dot 🟢🟢/🔴🔴, short flag strength 3, or two independent sources in the window) | pitch_candidate | meta-scout | 3 |
| research_ideas row | pitch_candidate | meta-scout | 4 |
| Theme with no ticker (macro, AI capex, policy) | grade_evidence for each portfolio name the Book impact line names; macro_check if it changes the macro read | meta-thesis-owner, meta-macro | 3 |

Dedupe key: `kind|ticker|source_ref` (sb id, Notion page id plus section, or signal id). Insert with ON CONFLICT DO NOTHING so a rerun never doubles the board. Drop pure duplicates of an item already graded in the last 30 days (same figure, same source): status dropped, result {reason}.

## Step 3. Dispatch workers
- One worker per portfolio ticker with queued owner tasks, plus one worker per queued numbers, street or technicals batch; at most 8 in parallel, all Agent calls in one message (subagent_type general-purpose). Write each worker's task list to `<scratchpad>/meta/<run>/tasks/<AGENT>-<KEY>.json` first.
- Worker prompt (self-contained): "You are the META <agent> for KEY. Load the skill <skill name> (or read it with the SRS skills_manager tool: action view, owner private:bobby-ashkenazi, name <skill name>) and follow it for the tasks in FILE. Run id RUN, mode MODE. Write your result JSON to OUT and reply with one status line."
- Order: numbers, street and technicals workers first when an owner task for the same ticker also needs them (earnings prep), so the owner reads fresh snapshots.
- Mark dispatched tasks in_progress. Rerun a worker once for unfinished tasks only; anything still unfinished goes back to queued with result {error}.
- If there are pitch_candidate tasks and today is the scout day (Thursday) or Bobby asked, launch meta-scout as one more worker. Otherwise the candidates wait on the board.

## Step 4. Build and rank callouts
Collect from worker results: thesis breaks, proposed thesis changes, strong read-throughs, earnings prep flags, numbers flags (consensus implies something the evidence contradicts), street shifts (rating or narrative turns), technical and crowding breaks. Add straight from the sweep: confluence (three or more independent sources on one ticker in the window, same direction), revision vs price disconnects from consensus-revisions and comps-screen pages, insider items from insider-selling pages, alt-data and Asia signals of strength 3, and a macro callout when meta-macro flags a regime change.

Rank score = magnitude (🔴🔴/🟢🟢 = 3, 🔴/🟢 = 2, 🔵 = 1) × book weight (portfolio 1.0, read-through 0.6, non-portfolio 0.4) × confluence (1 + 0.25 per extra independent source, cap 2) × source tier (1: 1.2, 2: 1.0, 3: 0.7) × freshness (1.0 today, 0.8 yesterday, 0.5 older) × kind weight.
Kind weight = (acted + acknowledged + 1) / (all resolved of that kind in 60 days + 2), read from meta_callouts. This is how Bobby's clicks teach the manager: kinds he keeps dismissing sink.

### Every callout is one of three sections
| section | What goes in it | Example |
|---|---|---|
| book | A new datapoint (company, channel, alt data, primary diligence, read-through) on a portfolio name | Unimicron raises Nov substrate prices 20-25% |
| positioning | Crowding, technicals, price action or our own valuation math on a portfolio name: signals, not news | ORCL crowded Q5 and 29.6% below its 200d; Hynix at 2.45x implies EPS 63% below consensus |
| ideas | Any name not in the portfolio, long or short, including new_pitch and confluence on non-portfolio names | HPQ short on memory costs |

A callout that mixes a datapoint with positioning goes in book, with the positioning in its body.

### Every callout carries a Position line
`position`: one of No change, Watching, Consider adding, Consider trimming, Hedge into the event, Short candidate, Long candidate, followed by ` - ` and the reason or the trigger that would change it. For portfolio names it must match meta_thesis_state (long with conviction intact means No change or Watching unless Bobby said otherwise). It is a suggestion; only Bobby changes stance. Ideas use Long candidate or Short candidate plus the number of independent inputs that agree.

### Open list, archive and backfill
- A callout Bobby has acknowledged, acted on or dismissed (meta_callouts status, or a meta_feedback doc with that status) is never written as an open item again. The page moves it to Archive the moment he clicks.
- It comes back only as a new callout with a new dedupe key, when there is materially new evidence (a new figure, a new source or a thesis break), and the headline then says what is new.
- Keep at most 15 open callouts, counting only unresolved ones: when Bobby clears callouts, the next run backfills with the next-ranked new ones so the list is never stale. Order within each section by rank.
- Expire open callouts older than 7 days that Bobby never touched (status expired).
- Each callout is one line of headline with the number in it, a two-line body (so what for the position), the position line, and evidence entries each with date, source and link. Never a callout without a traceable source.

## Step 5. Write
1. Supabase: meta_tasks status updates, meta_callouts inserts, meta_activity rows (one per task done and per callout).
2. Tech Daily (one ArtifactData batch, at most 50 writes): meta_callouts/latest (items[] with section and position, open items only), meta_board/latest, meta_activity/DATE (update), meta_runs/RUNKEY. Thesis, numbers, street and technicals docs are written by the workers. Never write or delete meta_feedback docs: they are Bobby's clicks and the Archive tab reads them.
3. Notion run page under Anthropic Output titled `META Agents · Daily — YYYY-MM-DD (AM|PM)`. Layout: header callout (window, items swept by source, tasks created, workers, callouts open and archived since last run) → 🌍 Macro in three lines (from the latest macro snapshot: what is happening, which subsectors are working and why) → 🎯 New on your names → 📈 Positioning and price → 💡 Ideas (callouts in these three sections, ranked, each ending with its Position line; then the candidates queued for the scout as a short list under Ideas) → 🧭 Thesis health table (ticker, stance, health, change since last run, crowding quintile, trend, pending proposals) → 🔗 Read-throughs → 📥 Inputs (every source with count or failure) → footer. Pages move to Archived after 7 days through the existing sweep.
4. Close the run: update meta_runs set finished_at, status, counts, notion_url.

## Step 6. Email trigger
If any new callout has rank score at or above 4.0 and is on a portfolio name, or is a thesis_break, hand those callout ids to meta-boss-email in datapoint mode (run it in this session, or tell Bobby if running interactively). Never send email; that skill only drafts.

## Chat reply (live runs)
Five lines: macro in one line, callouts (open by section, archived since last run, top headline), thesis health changes, tasks (created / done / queued), Supabase and Tech Daily writes. Then the Notion link.

## Final check
- Every input source listed in Inputs with a count or a failure reason.
- No callout without evidence links, a section and a position line. No resolved callout written as open. No stance or conviction changed by an agent.
- meta_runs closed; Tech Daily batch succeeded or the failure is reported.
- In test mode nothing was written except a meta_runs row with mode test and a (test) page.

## Suggested schedule
07:40 ET and 16:40 ET on weekdays (after meta-macro, the overnight transcript digest, Grok AM routines and morning digests), 10:00 ET Saturday before the weekly email.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
