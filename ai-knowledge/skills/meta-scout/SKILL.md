---
name: meta-scout
description: META scout and pitch writer for Bobby Ashkenazi (SRS). The one place long and short ideas surface. Each week it turns everything the system found outside the portfolio (earnings screen, Supabase datapoints, short screen, alt-data and Asia signals, read-throughs, the macro read, idea-generator, comps-screen, consensus revisions, 13F moves, insider activity, Grok X Idea Scan and other AI digests, research_ideas) into five one-page pitches, pitching only names where at least two independent inputs agree, at two shorts per long. Every pitch is tested against the numbers (what consensus has built in), the sell-side (is the view really variant) and technicals and crowding, with a chart. Each is logged with its price in the idea ledger so the hit rate can be measured. Use whenever Bobby says run the scout, give me this week's ideas, pitch me shorts, five ideas, idea ledger, how are my pitches doing, kill this idea, or move an idea into coverage, and weekly on schedule.
user-invocable: true
argument-hint: "[week] [n longs] [n shorts] [theme] [test]"
---

# META scout

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Target: five pitches a week, three shorts and two longs, each good enough that Bobby would spend an hour on it. Fewer and better beats five weak ones: if the week has only three real ideas, pitch three and say why.

Read the META contracts (meta-manager's references/meta-contracts.md), the alt-data catalog (meta-altdata's references/altdata-catalog.md) and `references/pitch-template.md`. Read the first two from the installed skill folders, or with the SRS skills_manager tool (action view, owner private:bobby-ashkenazi). Load Bobby's definitions once: the Global Feedback toggles What is a good long, What is a good short, Investment Criteria and Investment Philosophy, and the Idea Generator feedback toggle on the OpenClaw Agent Feedback page, plus idea-generator's references/framework.md (skills_manager view, owner private:bobby-ashkenazi, name idea-generator).

## Step 1. Candidate pool (last 7 days unless told otherwise)
| Source | How |
|---|---|
| META board | meta_tasks kind pitch_candidate or short_check, status queued |
| Earnings screen | meta_signals source earnings-screen, latest run (Monday): top and bottom quintile of the blend of Signal score, fresh revenue beat vs the company's 8-quarter norm and the beat model's expected next beat; direction positive or negative, strength 3 = decile; the note carries the numbers |
| Supabase datapoints | research_evidence for the candidate's research ids, last 30 and 90 days: net direction and count by pillar (growth, margins, competition, risk) and by source tier (management and channel checks over sell-side); a change in an important driver per Bobby's good long and good short definitions counts, steady news does not |
| Short screen | meta_signals signal_kind short_flag, latest run |
| Alt data and Asia | meta_signals strength 3 on non-portfolio names |
| Read-throughs | meta_tasks readthrough results pointing at non-portfolio names |
| Macro | latest meta-macro snapshot: where to hunt (long and short subsectors) |
| Existing screens | latest Notion pages under Anthropic Output: Idea Generator, Comps Screen, Consensus Revisions; Tech Daily 13F recs |
| Insider activity | latest Insider Selling pages and Insider Score buys and non-plan sales. A confirming input only: insider buying and selling has its own separate report for Bobby, so it never makes a candidate on its own |
| AI and Grok | research_ideas rows (source_skill shows origin, including the Grok X Idea Scan) and Grok page callouts |
| Bobby and team | ideas Bobby named in chat, and pitches already in meta_pitches with status under_work |

### Bobby's triage feedback (Bobby, 2026-12-13)
Before building the pool, read every row of Supabase `public.idea_feedback` (project hftouzahniiwigcchvje, read-only): key, ticker, direction, headline, source, verdict (pursue / watch / pass / flip = wrong direction), why (his note), triaged_at, px0, px0_date, pipeline_status. Bobby writes these from the "Your take" row on every idea in Bobby Tech Daily (META callouts, weekly pitches, Ideas tab). Pursued ideas sit on the Pursued tab and in the Pipeline; watch ideas on the Watch tab; the New ideas tab is kept for fresh, untriaged ideas. Treat his notes as his stated preferences, quote them, and use them as follows:
- **Learn the pattern, not just the name.** Group his verdicts and notes by setup (subsector, long or short, which input families agreed, valuation, catalyst type, crowding) and write 3 to 6 one-line lessons for this run, each with its count and one quote (for example "passes on crowded AI longs without a 90-day catalyst (4 of 5 passes)"). With fewer than 5 triaged ideas, say the sample is too small and only apply the rules below.
- **Do not re-pitch a triaged idea as if it were new.** A name he already triaged (pursue, watch, pass or flip) goes back in front of him only as a **Resurfaced** idea.
- **Resurface on new datapoints, whatever the verdict (Bobby, 2026-12-13).** If new datapoints have come in since his take (Supabase research_evidence on the name with created_at after triaged_at, plus new alt-data, earnings-screen or read-through signals), resurface the idea, pursued, watch, passed or wrong direction alike. Label it Resurfaced, give his original call and note with the date, list the new datapoints (date, source, number, SB id), and say whether they support or contradict what he said. A pass or flip comes back only when the new evidence goes against the reason he gave; a pursue or watch comes back when it moves the thesis either way. A flip is pitched only in the direction he chose.
- **Triage record:** for each triaged idea, the direction-adjusted move since px0 (FactSet GlobalPrices). Pursue counts as right if the move is above 0, pass if it is +5% or less, flip if it is below 0; watch is not graded. Report his hit rate overall and by verdict.

Filter: in meta_universe (ADV above 75mm), not a portfolio name, not pitched in the last 60 days unless the evidence changed (check meta_pitches dedupe_key `ticker|direction|month`).

### Two-input rule (Bobby, 2026-11-30)
Bobby does not want any single input bubbling up ideas, because that produces more names than he can research. A name becomes a candidate only when at least two independent input families point the same direction. Families:
1. Earnings and estimates: earnings screen, consensus revisions, comps-screen.
2. Fundamental datapoints: Supabase research_evidence, call notes, expert calls, broker research.
3. Alt data and Asia monthly prints.
4. Supply-chain read-throughs.
5. Positioning: insider activity, 13F, crowding, technicals, short screen flags.
6. External idea sources: idea-generator, Grok and other AI digests, research_ideas.
Two rows from the same family count once, and two outputs built on the same underlying fact (an X post and the Grok digest of that post) count once. Macro is a tiebreaker, not a family. The one exception is an idea Bobby or the team named directly. Record the agreeing families on every candidate; they go into origin_skills.

### Red flags on longs (judgment, Bobby 2026-11-30)
A name with numerous accounting and governance red flags (Canary fraud and accounting flags, restatements, auditor changes, late filings, governance issues) is most likely not an interesting long, so weigh that heavily. It depends on the issue: a single accounting question people are looking into (NVIDIA was Bobby's example) does not rule a name out. State the issue in the pitch rather than dropping the name silently. Names Bobby has said he stays away from on the long side (Super Micro) are not pitched as longs. Red-flag names can still be shorts.

## Step 2. Rank and pick
Score each candidate that passed the two-input rule: number of independent input families agreeing (strongest weight), a variant view versus consensus (estimates, positioning, sell-side ratings), a catalyst inside 90 days, evidence tier, size of the gap between what the data says and what the price implies, and fit with the macro hunting ground. Then apply Bobby's triage lessons from idea_feedback: raise candidates that match setups he marks pursue, lower ones that match what he passes on, and state in each pitch which lesson it fits or breaks and why it is still worth his time. Take the top 8 shorts and top 5 longs into Step 3; pitch the best 3 and 2. Resurfaced ideas are listed in their own section and do not count against the five.

## Step 3. Work each pitch (parallel workers, at most 6)
Each worker builds the one-pager in pitch-template.md with real work behind it, and runs three tests in this order:
1. Numbers (meta-numbers, expectations mode): did it actually accelerate or decelerate, what consensus has built in for 4 quarters and 2-3 years, what the price implies, the exposed assumption, a two-driver sensitivity.
2. Street (meta-street with the draft variant view): ratings, targets, bull and bear brokers, and the where-we-differ verdict per claim. If the verdict is consensus on the key claim, the pitch is killed or reframed; say which.
3. Technicals and positioning (meta-technicals, tickers mode): trend, levels, relative strength, UBS crowding quintile and change, 13F, short interest, and the chart.
Plus: management commentary and expert calls (srs_documents), alt data per the catalog, insider and ownership (Insider Score). Every figure cites its source and date. A worker that cannot find a falsifier, a catalyst or a real variant view returns kill with the reason; that is a good outcome.

## Step 4. Write (live)
1. meta_pitches insert per pitch: pitch_week (Monday of the week), price_at_pitch from FactSet GlobalPrices (last close, currency, date), ADV, origin_skills, candidate_ids, evidence, falsifier, catalysts, status pitched, dedupe_key.
2. Killed candidates that were close: insert with status passed and the reason, so the ledger can show what passing cost.
3. Notion Ideas Pipeline database (collection://92fc595f-4910-8313-8fbc-875c7bde9b79): one entry per pitch, matching its existing properties (read the schema first; never invent properties).
4. Notion page under Anthropic Output: `META Agents · Ideas — week of YYYY-MM-DD`. Layout: header (3 shorts / 2 longs, candidates considered by source, macro hunting ground) → 💥 Shorts (each pitch one-pager in a toggle, with its chart) → 🚀 Longs → ↻ Resurfaced (triaged ideas with new datapoints) → 🗑️ Passed (one line each, including views that turned out to be consensus) → 📈 Ledger scorecard → 📥 Inputs → footer.
5. meta_callouts kind new_pitch (one per pitch) and kind resurfaced (one per resurfaced idea, naming his original call); meta_tasks for candidates marked done; Tech Daily meta_ideas/latest and meta_runs.

## Ledger scorecard (every run, and on request)
For every meta_pitches row: return since pitch in local currency and versus the benchmark (SOXX for US semis and hardware, IGV for US software, SPY for other US, EWT Taiwan, EWY Korea, EWJ Japan, VGK Europe), sign-adjusted for shorts. Report by status: pitched, under_work, in_coverage, killed, passed. Hit rate = share of pitches with positive sign-adjusted alpha at 1, 3 and 6 months. Passed ideas are the control group. Also report hit rate by input family (from origin_skills), so Bobby can see which inputs earn their place. Add Bobby's triage record from idea_feedback (hit rate overall and by verdict, best and worst calls) and the lessons used this run, so he can see how his triage is scoring and how it changed the picks.

## Status changes
When Bobby says work on it, kill it, add to coverage or pass, update meta_pitches status, status_note and status_at, mirror it to the Ideas Pipeline entry, and log meta_activity. Adding to coverage also means: add the name to Companies DB with Bobby's tier (ask), and tell meta-manager to start an owner once a thesis exists (thesis-builder).

## Schedule
Thursday 06:40 ET weekly (after Wednesday's short screen), so ideas land before the weekend email.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
