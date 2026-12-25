---
name: meta-universe
description: META idea-universe builder for Bobby Ashkenazi (SRS). Screens FactSet for every global technology and industrials company with three-month average daily turnover above 75 million USD, reconciles it with the Master comps file and the Companies DB tiers, and stores it as the universe every META scout and screen works from. Use when Bobby says refresh the universe, rebuild the META universe, how many names are in my universe, add Japan industrials to the universe, or before the first scout run, and weekly on schedule.
user-invocable: true
argument-hint: "[adv threshold mm] [regions] [test]"
---

# META universe builder

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Read the META contracts (meta-manager's references/meta-contracts.md: from the installed skill folder, or with the SRS skills_manager tool, action view, owner private:bobby-ashkenazi, name meta-manager). Output is the meta_universe table; every other META skill reads it instead of screening again.

## Step 1. Screen (FactSet CompanyScreener)
Working query, verified 2026-11-30 (XP_TURNOVER is in thousands, so 75000 = 75mm USD):
```
data_type="search", contentSets=["Factset Prices","Factset Entity"], currencyConversion="USD",
filters=[{"joinType":"AND","criteria":[
 {"contentSet":"Factset Entity","fieldName":"FR_RBICS_NAME_ECON","operator":"IN","values":["Technology","Industrials"]},
 {"contentSet":"Factset Entity","fieldName":"ISON_SECONDARY","operator":"EQ","values":["0"]},
 {"contentSet":"Factset Entity","fieldName":"FREF_ENTITY_CHARACTERISTICS_PUB","operator":"EQ","values":["1"]},
 {"contentSet":"Factset Prices","fieldName":"XP_TURNOVER","operator":"GT","values":["75000"],
  "dateRange":{"startDate":"-3M","endDate":"0D","operation":"AVG"},"period":"daily"},
 {"contentSet":"Factset Entity","fieldName":"FREF_ENTITY_COUNTRY","operator":"IN","values":[REGION LIST]}]}],
sort=["-Factset Prices:XP_TURNOVER"]
```
Run it once per region block so no single result is truncated: (1) UNITED STATES; (2) CANADA plus Latin America; (3) Western Europe and UK; (4) JAPAN; (5) TAIWAN, KOREA, SOUTH KOREA; (6) CHINA, HONG KONG; (7) INDIA, Southeast Asia, Australia, Israel and the rest. Page through every block until a short page. The screener returns ticker, name and fsym_id only.

## Step 2. Enrich and verify
1. FactSet GlobalPrices for each fsym_id in batches: last price, 3-month average daily value traded in USD, market cap. Recompute ADV yourself; keep names at or above the threshold (default 75mm). Spot-check five names of different currencies against the screener; if they disagree by more than 10%, trust your recomputation and note it. Visible Alpha daily market data in Snowflake (SRS_VENDORS.FUNDAMENTALS) is the fallback for price and volume.
2. Sector and industry from FactSet Entity (RBICS economy, industry).
3. Master comps: mark in_master_comps by matching the newest Master comps CSV (comps-screen's parse_comps.py approach: OneDrive Trading comps, sharepoint_search Master comps csv).
4. Tier from Companies DB (match Ticker and BBG Ticker).
5. Always include all 14 portfolio names and every Companies DB Tier 1-3 name, even below the threshold, flagged in notes.

## Step 3. Write (live)
Upsert meta_universe (as_of today); delete rows whose as_of is older than 21 days and that are not in the new screen (the universe table is the only META table where deletes are allowed). Record counts by region, sector and tier in meta_runs. Tech Daily: set meta_runs/RUNKEY. No Notion page unless Bobby asks; the chat reply gives counts, names added and dropped versus last week, and the ten largest by ADV that are not in Master comps (the coverage gap).

## Schedule
Sunday 18:20 ET weekly.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
