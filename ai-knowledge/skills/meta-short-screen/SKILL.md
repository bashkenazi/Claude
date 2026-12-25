---
name: meta-short-screen
description: META short screen for Bobby Ashkenazi (SRS). Scores every name in the META universe (global tech and industrials above 75mm ADV) for short potential by combining Canary accounting, fraud and business-quality flags, Insider Score insider selling, 10b5-1 changes, ATMs, lockups and pledges, UBS and 13F crowding, technical breakdowns, consensus that implies an acceleration or peak margins the evidence does not support, valuation versus growth, alt-data deterioration (hiring, sales-org health, web traffic, spend surveys), negative expert-call and broker evidence and the macro read, then hands the best candidates to the scout. Use when Bobby says run the short screen, find me shorts, short ideas, build a short pipeline, who looks expensive and broken, recession shorts, crowded shorts, or weekly on schedule.
user-invocable: true
argument-hint: "[theme] [regions] [top n] [test]"
---

# META short screen

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Bobby wants two shorts for every long. Shorts need different evidence than longs: something the market has not priced that makes numbers too high, plus a reason it surfaces soon. This screen finds candidates; meta-scout turns the best into pitches.

Read the META contracts (meta-manager's references/meta-contracts.md) and the alt-data catalog (meta-altdata's references/altdata-catalog.md): from the installed skill folders, or with the SRS skills_manager tool (action view, owner private:bobby-ashkenazi). Load Bobby's own definitions before scoring: the What is a good short and Investment Criteria toggles under Global Feedback on the OpenClaw Agent Feedback page, and idea-generator's references/framework.md short tiers (skills_manager view, owner private:bobby-ashkenazi, name idea-generator). His standing short themes (2026 Updates emails): expensive industrials that get hurt in a recession; names with asymmetric downside in a perceived mass-unemployment scenario; cyclicals at peak margins with consensus extrapolating the peak (memory, NAND, substrates, other names in the comps-screen CYCLICAL set). Read the latest meta-macro snapshot for where to hunt (subsectors with falling estimates and high crowding).

## Step 1. Universe
meta_universe rows as of the last refresh, minus the portfolio longs. If meta_universe is older than 10 days, say so and run meta-universe first.

## Step 2. Factor pulls (batch, cheap first)
| Factor | Source | Bad sign |
|---|---|---|
| Accounting and governance | Canary flag_screen (categories accounting_and_disclosure, illegal_or_questionable, management_track_record, questionable_associations; since 180 days; severities red and orange) | red flags, rising count |
| Business quality | Canary business_quality_score | D or F, or a downgrade |
| Insider behaviour | Insider Score get_insider_transactions, tenb5_plans (new plans, cessation), and the insider-selling skill's patterns for the top 20 only | cluster selling, plan adoptions after a run, option skimming |
| Supply overhang | Insider Score stock_lockups (next 60 days), atm_announce and atm_sales, pledged_shares | release above 5% of float, new ATM, large pledges |
| Crowding | UBS crowding (S3 ai/crowding/data.json: quintile 5, rising delta_91d, most_long_crowded list; field guide in meta-technicals) and the thirteenf-tracker 13F data | crowded long, crowding rising into weakening evidence |
| Technicals | meta-technicals candidates mode on the top 40: below the 200-day line, relative strength rolling over, failed breakout | crowded long breaking down |
| Estimates vs cycle | Master comps (comps-screen parse) for NTM and CY27 revisions, margins versus 10-year history (industry-cycle data where it exists); meta-numbers expectations mode on the top 15 | consensus margins at or above the prior peak while revisions roll over; consensus implies an acceleration the evidence does not support |
| Valuation vs growth | Master comps PEG and EV/sales vs subsector | top decile multiple with decelerating growth |
| Alt-data deterioration | meta_signals (direction negative, last 60 days), Revelio hiring freeze, RepVue quota attainment, SimilarWeb, ETR net score | two or more negative readings |
| Qualitative | research_evidence and research_ideas negative items in 60 days, BWG, Cleveland, Third Bridge negative entity scores (Snowflake timelines) | expert or channel evidence of share loss or pricing pressure |
| Street | FactSet ratings for the top 15: share of buys and target upside; meta-street on the final 10 | near-unanimous buys with targets above the price and nobody arguing the bear case |
| Price | FactSet GlobalPrices: 3M and 12M return, distance from 52-week high; short interest from FactSet Ownership if available | big run-up into weakening evidence |

## Step 3. Score
Each factor scores 0 to 3. Short score = 2 × qualitative + 2 × estimates-vs-cycle + 1.5 × accounting + 1.5 × alt data + crowding + technicals + street + insider + overhang + valuation + price. A name needs at least one fundamental factor (qualitative, estimates, accounting or alt data) at 2 or higher; valuation, crowding or technicals alone never qualify. Add a catalyst field (earnings date, lockup date, investor day, monthly print) from FactSet CalendarEvents; no catalyst within 90 days halves the score. A heavily short-crowded name (UBS most_short_crowded) carries squeeze risk: note it and halve the score unless the fundamental factors score 3.

## Step 4. Write (live)
1. meta_signals: one short_flag row per name with a score at or above the cut (top 25 by default), metric short_score, note = the two strongest factors with numbers.
2. meta_tasks: short_check tasks for meta-scout for the top 10.
3. Notion page under Anthropic Output: `META Agents · Short Screen — YYYY-MM-DD`. Layout: header (universe size, names scored, cut, macro hunting ground) → 💥 Top 10 (ticker, score, two-line case with numbers, crowding quintile, trend, street skew, catalyst, what would make it wrong) → 🎯 By theme (recession industrials, peak-cycle, broken growth, governance, crowded unwinds) → 📊 Full top 25 table with factor scores → 📥 Inputs (sources and failures) → footer.
4. meta_runs and Tech Daily meta_runs and meta_activity docs.

## Schedule
Wednesday 06:20 ET weekly, so the Thursday scout has fresh candidates.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
