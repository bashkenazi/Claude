# META shared contracts (v1.3, 2026-11-30)

META is Bobby Ashkenazi's (SRS) multi-agent research system (renamed from GRIMM on 2026-11-30). Every meta-* skill reads and writes the same stores below. This is the master copy; other META skills read it from here.

Before calling tools, also read `references/tool-quirks.md` in this skill (meta-manager): known tool failures and their fixes from the test run.

Name collision: META the system is not Meta Platforms (ticker META). META's own Notion pages are titled `META Agents · ...`; never route the system's pages, or the word META in them, to the META ticker.

## Rule amendments (2026-11-30, from the test run; these override any skill body)
1. Callout kind weight is 1.0 for any kind with fewer than 5 resolved callouts in 60 days; the learned formula applies only after that, so the 4.0 email trigger can fire from day one.
2. Read-through fan-out: create readthrough tasks only for links of strength 2 or 3, at most 4 portfolio owners per event (strongest links first); the rest go in the run page only.
3. Earnings prep and call-note items have their own callout kinds: earnings_prep and call_note.
4. When the Agent tool is unavailable, run workers one after another, most material first, and report coverage.
5. Team call notes (meta-call-notes) are a primary input: a Tier 1 call-note fact on a tenet ranks with source tier 1.2.
6. The portfolio is the 14-name table below, as Bobby set it on 2026-11-30. It wins over Companies DB Tier 1 (which still lists other names, e.g. AMD, NVDA, CLS, CRDO, TWLO, INFY). Owners run only for the table; list the differences once in Inputs. Bobby changes the portfolio by telling META, and the table here is updated.
7. Output cards (Bobby, 2026-12-25): every callout, call-note fact and theme shown in Tech Daily carries a `card` (see meta_callouts/latest below and datapoint-filter references/output-card.md): one-line takeaway first, then bullets each led by the variable, then the source.

## The agents
| Skill | Role |
|---|---|
| meta-manager | coordinator: sweep, route, dispatch, rank callouts, publish |
| meta-call-notes | reads the team's call-notes databases (Bobby, Rebecca, Poojan, Team, Adish) and routes facts |
| meta-thesis-owner | one per portfolio name: grade evidence against tenets, keep thesis current, propose changes |
| meta-numbers | quick quarterly review, acceleration check, what consensus has built in for 4 quarters and 2-3 years, key assumptions and sensitivities |
| meta-street | sell-side view: ratings, targets, narrative, bull and bear cases by broker, and where a variant view really differs |
| meta-technicals | price trend, levels, relative strength, UBS crowding and positioning, charts |
| meta-macro | what is happening in macro, which subsectors are working and why, implications for the book |
| meta-altdata | alt data and Asia monthly data, signals |
| meta-readthrough | supply-chain map and event read-throughs |
| meta-universe | idea universe: global tech and industrials above 75mm ADV |
| meta-short-screen | weekly short scoring of the universe |
| meta-scout | 5 pitches a week, 3 shorts and 2 longs, idea ledger |
| meta-boss-email | drafts of weekly Updates and same-day datapoint emails to Karthik |

## Objectives (what every agent optimises for)
1. Cover the portfolio more thoroughly: catch thesis-relevant evidence before the stock moves, keep every thesis and its numbers current.
2. Generate 5 new ideas per week from global tech + industrials with ADV above 75mm USD, at 2 shorts to 1 long (target 3 shorts and 2 longs a week). Every variant view is tested against the numbers, the sell-side and positioning.
3. Help Bobby write emails to Karthik Sarma (his boss) that show he is first, concise and has a view: weekly Updates plus same-day datapoint emails.

## The portfolio (Tier 1 owners)
| Key | Company | BBG | research_id(s) | FactSet / Quartr hint |
|---|---|---|---|---|
| TSM | TSMC | 2330 TT, TSM US (ADR) | 3 (also 678) | 2330-TW; ADR TSM-US. One owner; track ADR premium |
| 000660-KS | SK Hynix | 000660 KS | 2 | 000660-KR |
| 285A-JT | Kioxia | 285A JT | 80 (also 193) | 285A-JP |
| 3037-TT | Unimicron | 3037 TT | 9 | 3037-TW |
| 2383-TT | Elite Material (EMC) | 2383 TT | 117 | 2383-TW |
| 4062-JT | Ibiden | 4062 JT | 87 (also 736, 717) | 4062-JP |
| ORCL | Oracle | ORCL US | 13 | ORCL-US |
| ANTH | Anthropic | ANT US | 105 | ANT-US (newly listed; research ticker ANTH) |
| COHR | Coherent | COHR US | 11 | COHR-US |
| MDB | MongoDB | MDB US | 55 | MDB-US |
| FRMI | Fermi | FRMI US | 435 | FRMI-US |
| FROG | JFrog | FROG US | 518 | FROG-US |
| CRWD | CrowdStrike | CRWD US | 26 | CRWD-US |
| AAPL | Apple | AAPL US | 133 | AAPL-US |

The keys above match the Tech Daily Stocks tab keys (e.g. 000660-KS, 285A-JT, TSM).

## Fixed references
| Item | Identifier |
|---|---|
| Supabase project (only this one) | hftouzahniiwigcchvje. Never write to wjpjpzdzpsauwjccxaec |
| Bobby Tech Daily (ArtifactData url) | https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9 (same artifact as https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc). The META views are in its published file meta/meta-tab.js |
| Notion Anthropic Output (all AI and Grok output) | 2d0c595f4910838a82bf0110e2694937 ; Archived child eaac595f4910839e9ddc8172773b9b33 |
| Notion Openclaw Output | 5d4c595f491082e0bcc101c9f87615e0 |
| Notion OpenAI Agent Output | ca5c595f4910834d9a95812866d36f22 |
| OpenClaw Agent Feedback page (feedback toggles) | 576c595f491082d689e581151461103e |
| SRS Workspace Link Sheet (ID map) | 421c595f491081bebdd1ff2f165817df |
| Companies DB | collection://dafc595f-4910-83ae-854b-87195fe454aa |
| Ideas Pipeline DB (Notion) | collection://92fc595f-4910-8313-8fbc-875c7bde9b79 |
| Team call notes | see meta-call-notes (BA Master, RC, Poojan, Team, Adish Companies) |
| UBS crowding (S3) | ai/crowding/data.json (see meta-technicals) |
| Boss | Karthik Sarma, karthik.sarma@srsfund.com |
Any Notion ID shaped xxxa883333de... is retired; resolve through the Link Sheet.

## Supabase tables (all public schema)
Existing, owned by other skills (read; write only as their contract allows):
- research (directory; id = research_id), research_evidence (datapoints: id, research_id, field_key, evidence_text, field_impact, event_date, primary_source, secondary_source, created_at, source_type, confidence; the Datapoint Filter governs inserts), evidence_scores, thesis_tenets, thesis_tenet_evidence, research_ideas (candidate idea pool from other skills), output_sweep_ledger, tech_daily_snapshots, model_forecasts (stale; house numbers are on thesis pages), earnings_prints, earnings_metrics, guidance_history, company_kpis.

META tables (created 2026-11-30):
- meta_runs(id, skill, started_at, finished_at, mode live|test, trigger scheduled|manual, status running|ok|partial|failed, counts jsonb, notion_url, notes jsonb)
- meta_tasks(id, run_id, ticker, research_id, kind, source_kind, source_ref, source_url, summary, priority 1-5 (1 = highest), owner_skill, status queued|in_progress|review|escalated|done|dropped, result jsonb, dedupe_key unique)
  kind: grade_evidence, readthrough, altdata_check, asia_print, short_check, pitch_candidate, thesis_review, email_item, numbers_review, street_check, technical_check, macro_check, other
- meta_activity(id, at, run_id, task_id, actor, ticker, action, detail, link)
- meta_callouts(id, run_id, kind, tickers[], direction, headline, body, evidence jsonb, rank_score, status open|acknowledged|acted|dismissed|expired, bobby_note, resolved_at, emailed_at, dedupe_key unique)
  kind: thesis_break, thesis_change_proposal, confluence, readthrough, revision_vs_price, insider, altdata, asia_print, new_pitch, crowding, technical, macro, numbers, street, earnings_prep, call_note, other
- meta_thesis_state(ticker pk, research_id, company, page_url, stance long|short|watch, summary_pitch, overall_conviction, health intact|watch|pressured|broken, tenets jsonb, scorecard jsonb, pending_changes jsonb, last_evidence_at, updated_at, updated_by)
- meta_snapshots(ticker, kind numbers|street|technicals|macro, as_of, payload jsonb, notion_url, run_id; pk ticker+kind+as_of). Macro uses ticker MACRO.
- meta_pitches(id, pitch_week, ticker, company, direction long|short, headline, setup, variant_view, key_variable, evidence jsonb, falsifier, catalysts jsonb, origin_skills[], candidate_ids[], price_at_pitch, price_ccy, price_date, adv_usd_mm, status pitched|under_work|in_coverage|killed|passed, status_note, status_at, notion_url, dedupe_key unique)
- meta_universe(ticker pk, fds_id, name, country, sector, industry, mcap_usd_mm, adv_usd_mm, in_master_comps, tier, as_of)
- meta_links(src_ticker, dst_ticker, relation supplier_of|customer_of|competitor|same_chain|partner|jv_partner|acquirer_of|investor_in, strength 1-3, pct_revenue, evidence_kind filing|transcript|expert_call|broker|seed, note, source, updated_at)
- meta_signals(id, run_id, as_of, ticker, signal_kind altdata|asia_print|short_flag|readthrough|screen|crowding|technical|macro|consensus|street, source, metric, value, prior, change_pct, unit, direction, strength 1-3, note, link, dedupe_key unique)
- meta_email_log(id, kind weekly|datapoint, subject, outlook_draft_id, callout_ids[], evidence_ids[], status drafted|sent_by_bobby|discarded)

Write rules: insert with ON CONFLICT (dedupe_key) DO NOTHING; quote free text with dollar quoting ($m$...$m$); every run opens a meta_runs row first and closes it last; every material action adds one meta_activity row. Never UPDATE or DELETE research_evidence.

## Tech Daily collections (display layer, written through ArtifactData)
Supabase is the record; Tech Daily is the view. At the end of a run, the skill that changed something publishes a compact snapshot doc. Batch at most 50 writes, pin existing docs with if_version (read first), never republish the page for a data change. Drop the test flag (test: true) when overwriting a doc seeded by the 2026-11-30 test run.
| Collection / doc | Writer | Shape |
|---|---|---|
| meta_thesis/KEY (KEY as in the portfolio table, e.g. 000660-KS) | meta-thesis-owner, plus numbers, street and technicals blocks merged by those agents with update | {ticker, company, stance, summary_pitch, overall_conviction, health, tenets[{n,title,conviction,health,last}], scorecard[{date,tenet,dot,text,source,sb}], pending_changes[{id,tenet,proposal,why,evidence}], numbers{as_of, accel, consensus_4q, consensus_3y, implied}, street{as_of, ratings (string), pt (string), narrative, where_we_differ[{claim,verdict}]}, technicals{as_of, trend, rsi, rs_3m, crowding_score, crowding_q, series{dates[], close[], ma50[], ma200[]} (last 260 sessions), chart_url}, page_url, updated} |
| meta_macro/latest | meta-macro | {as_of, headline, regime, drivers[] (strings), subsectors[{name, r1w, r1m, ytd, why}] sorted best to worst 1M, book_implications[] (strings), calendar[], tech_view{as_of, bullets[] (3-4, bolded lead phrase + numbers), better[{where, why}], worse[{where, why}]} (Bobby, 2026-12-25)} |
| meta_callouts/latest | meta-manager | {generated, items[{id,kind,tickers,direction,headline,body,evidence[{text,source,date,link}],rank,status,card}]} max 15 open items, rank order; id = the meta_callouts row id. `card` (required from 2026-12-25, Bobby's Output card standard in datapoint-filter references/output-card.md) = {takeaway (one line, what the source says with the key number, bold numbers with **), dir pos/neg/inf/mix, bullets[{var, text}] 2-5 each led by the variable it is about (Price, Volume, Funding, Competition...), source (one line: who · where · SB ids · YYYY-MM-DD)}. The page shows the card in place of headline/body; keep headline/body for email and Notion. |
| team_calls/latest | team call-notes refresh | {rows[[id, date, ticker, company, kind, sentiment, text, by, analyst, note, status]], themes[], cards{ROW_ID: {takeaway, bullets[{var, text}]}}}. `cards` (Bobby, 2026-12-25): one card per row in the same format; the row's by/analyst stay as the source line. |
| meta_board/latest | meta-manager | {generated, counts{queued,in_progress,review,escalated,done_7d}, tasks[{id,ticker,kind,summary,owner,status,priority,updated}]} last 150 |
| meta_activity/YYYY-MM-DD | every META skill (update, append) | {date, items[{at,actor,ticker,action,detail,link}]} |
| meta_runs/YYYY-MM-DDTHHMM-skill | every META skill | {skill, run_id, status, counts, notion_url, started, finished, tokens_est} |
| meta_ideas/latest | meta-scout | {week, target{short:3,long:2}, pitches[{id,ticker,direction,headline,status,price_at_pitch,ret_since,notion_url}], hit_rate{n,pct_right,avg_alpha}} |
| meta_feedback/CALLOUT_ID | the page (Bobby clicks) | {status acknowledged|acted|dismissed, note, at}. meta-manager reads these and copies them into meta_callouts |

The page renders these in a META tab (callouts with acknowledge / acted / dismiss buttons, macro, task board, activity, run health), a callouts and macro panel at the top of Today, a META block on each portfolio stock page (thesis health, tenets, proposals, numbers, street, technicals with a price chart drawn from technicals.series, evidence scorecard), and a META ideas panel on Pipeline.

## Charts
Charts are PNGs made with matplotlib (house style: clean white background, one accent colour per series, labelled axes, source and as-of date in the footer). Notion embedding does not work from these sessions (see tool-quirks.md): copy PNGs to s3-browser/personal/me/meta/charts/<TICKER>_<kind>_<date>.png with the s3 tool and link them; Tech Daily draws the interactive version from the series data.

## Evidence grading scale (shared)
Dots: 🟢🟢 strongly confirms, 🟢 confirms, 🔵 mixed or neutral, 🔴 contradicts, 🔴🔴 strongly contradicts. Map to evidence_scores score +2..-2.
Health of a thesis: intact (no 🔴 in 30 days on any tenet), watch (one tenet with net 🔴 in 30 days), pressured (two tenets, or one 🔴🔴 on the top tenet), broken (a stated falsifier hit). Only Bobby changes stance or conviction.

## Source tiers (from thesis-builder)
Tier 1 management in private (including team call notes from 1x1s and IR calls). Tier 2 earnings calls, conferences, primary diligence (Cleveland, BWG, Third Bridge, SemiAnalysis, Edgewater, team expert calls), alt data. Tier 3 sell-side, news, X, Substack, Reddit, Grok and other AI digests (always trace an AI-digest claim to its underlying source before grading it 🟢🟢 or 🔴🔴).

## Modes
live (default) and test. test, dry run, stage only or don't upload means: no Supabase writes except meta_runs with mode test, no Tech Daily writes, no Notion edits outside a page titled with (test), no Outlook drafts.

## Page titles and footer
Every META Notion page title starts with `META Agents · `. Footer on every page: Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls · W workers)

