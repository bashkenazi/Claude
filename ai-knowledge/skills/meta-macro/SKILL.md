---
name: meta-macro
description: META macro agent for Bobby Ashkenazi (SRS). Writes one macro view of what is happening (rates, dollar, oil and energy, credit, growth and inflation data, policy and trade, AI capex), which subsectors of tech and industrials are working and which are not and why, how crowding and estimate revisions are moving by subsector, and what it means for Bobby's book and idea search. Use whenever Bobby says what is happening in macro, macro view, what is working, which subsectors are working, why is semis down, sector rotation, what is the market doing, or for the scheduled morning macro read.
user-invocable: true
argument-hint: "[daily|weekly] [test]"
---

# META macro agent

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

One view, not a data dump: what is moving markets, which parts of Bobby's universe are working, why, and what that means for his names and for where to hunt for ideas.

Read the META contracts (meta-manager's references/meta-contracts.md: from the installed skill folder, or with the SRS skills_manager tool, action view, owner private:bobby-ashkenazi, name meta-manager).

## Step 1. Markets and macro data
- FactSet GlobalPrices for 1 day, 1 week, 1 month and year to date: S&P 500, Nasdaq 100, Russell 2000, SOX, IGV, XLI, Taiwan TAIEX, KOSPI, Nikkei, Stoxx 600; US 2 and 10 year yields; DXY, USD/JPY, USD/TWD, USD/KRW; WTI and Brent; copper; gold; high-yield spread proxy (HYG); VIX.
- FactSet Macroeconomics for the latest prints and the next 10 days' calendar: payrolls, CPI and PCE, ISM manufacturing and services, retail sales, jobless claims; Korea exports (KR.FTEXP), Taiwan exports and export orders (TW.FTEXP, TWFT0987155); China PMI. Report the print versus the prior and versus consensus where available.

## Step 2. What is working (subsectors)
- Master comps subsector groups (comps-screen's parse_comps.py on the newest Master comps CSV): median 1 week, 1 month and year to date return per group, ranked; the three best and three worst.
- Estimate revisions by group (latest consensus-revisions page, or the comps file's 4-week revision columns): are the winners being revised up (fundamental) or only re-rated (multiple)?
- Crowding by group: the UBS crowding feed (S3 ai/crowding/data.json, see meta-technicals) sector heatmap and 91-day positioning drift; is money crowding into or out of the winners.
- Why: for each of the top and bottom three groups, the two or three causes with evidence (research_evidence and meta_signals in 7 days grouped by subsector, the Grok and digest pages under Anthropic Output, broker strategy notes via the alphasense skill, macro prints from Step 1). Name the cause, the date and the source; no generic commentary.

## Step 3. Implications
- For the book: which portfolio names are on the right or wrong side of the moves (factor and subsector), which tenets the macro touches (e.g. a stronger yen for Kioxia and Ibiden, rates for software multiples, power and credit for FRMI, AI capex for the hardware chain).
- For the idea search: subsectors where estimates are falling while crowding is high (short hunting ground) and where revisions are rising while positioning is light (long hunting ground). meta-scout and meta-short-screen read this.
- Regime flag: risk-on, risk-off or rotation, and whether it changed since the last run. A change is a macro callout.

## Output
- Notion page under Anthropic Output: `META Agents · Macro — YYYY-MM-DD`. Layout: headline (one sentence) → 🌍 What is happening (5 bullets with numbers) → 📈 What is working and why (ranked subsector table: group, 1W, 1M, YTD, revisions, crowding, why) → 📉 What is not working and why → 🎯 Book implications → 🔎 Where to hunt (longs, shorts) → 📅 Next 10 days calendar → 📥 Inputs → footer. Include one chart: subsector 1 month return versus 4-week revision, bubble size crowding.
- meta_snapshots (ticker MACRO, kind macro) and Tech Daily meta_macro/latest in the shape in the contracts.
- **What it means for tech (Bobby, 2026-12-25), required every run.** Also write `tech_view` into meta_macro/latest; the Today tab shows it at the top of "Macro indicators, explained":
  - `tech_view.as_of` (YYYY-MM-DD).
  - `tech_view.bullets`: 3-4 plain-English bullets on what today's macro means for tech, each led by a bolded phrase and carrying numbers (e.g. **Rotation, not risk-off:** S&P +0.7%, HYG +0.2%, but SOXX -4.7% 1W vs IGV +3.6%). Cover: risk-on/off/rotation, the main driver for AI hardware, what rates and the dollar do to tech multiples, and the next 2-3 dated tests with consensus. Bobby is new to macro, so say why each matters for tech in a few words.
  - `tech_view.better` and `tech_view.worse`: 3-5 each, `{where, why}`. `where` is a subsector or group (Power / IPPs, Software ex-EDA, Memory ex-Korea); `why` is one line with the number that justifies it (1M move, crowding, revisions, a policy or data point). Build from the Where-to-hunt step, but phrase as where in the market is better or worse to be.
- meta_signals kind macro for a regime change or a macro print more than 2 standard deviations from consensus.
- Weekly mode (Friday 16:30 ET) adds week-over-week changes and a three-line paragraph Bobby can lift into the Updates email.

## Schedule
Daily 07:05 ET (before meta-manager), weekly Friday 16:30 ET.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.

