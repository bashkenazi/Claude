---
name: catalyst-calendar
description: Catalyst calendar for Bobby Ashkenazi (SRS). For one ticker, or a forward window across the portfolio, builds a dated list of every catalyst (earnings and guides, lock-up tranches such as merger-consideration blocks, investor and analyst days, sell-side conferences, 10b5-1 plan and insider trading windows, index adds, deletes and rebalances, product launches and regulatory dates), each with its date, whether it is confirmed or projected, and the share overhang it carries in shares, percent of shares outstanding, days of ADV and dollars. Publishes it to Anthropic Output, files it to the Catalyst Calendar toggle on the Thesis - Revised page (or the Tech Daily thesis inbox on scheduled runs) and to the Tech Daily Stocks tab, so it no longer lives only in initiation text. Runs weekly across the portfolio as a routine. Use when Bobby says catalyst calendar, catalysts on a ticker, what is coming up, upcoming events, when does the lock-up roll off, how big is the overhang, next 30 or 90 days for the book, or when a deep dive, thesis-owner or meeting-prep run needs the catalyst list. Not for insider selling history (insider-selling) or conference meeting logistics (corporate-access).
user-invocable: true
argument-hint: "[ticker or tickers | portfolio] [days ahead, default 365]"
---

# Catalyst Calendar

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

## 0. Fixed references (never rebuild from memory)

| What | Where |
|---|---|
| Universe (Company / Ticker / Sector / Tier) | Companies DB `collection://dafc595f-4910-83ae-854b-87195fe454aa`; stale page IDs resolve through the Link Sheet `421c595f491081bebdd1ff2f165817df` |
| Feedback page | OpenClaw Agent Feedback `576c595f491082d689e581151461103e` (the old `33aa8833…` ID is retired) |
| Output parent | Anthropic Output `2d0c595f4910838a82bf0110e2694937` |
| Thesis page | the ticker's "Thesis - Revised" page (Companies DB link, else Notion search "<Company> - Thesis Revised") |
| Tech Daily | artifact `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`: `stock_std/<KEY>` fields `catalysts`, `catalysts_meta`, `catalysts_page`; `thesis_inbox/<id>` for scheduled runs |
| Sizing script | `scripts/overhang.py` |
| Source calls | `references/sources.md` |
| Datapoint Filter / Supabase | not used: see section 0c |

Load these tools in one ToolSearch batch at the start: `select:mcp__FactSet__FactSet_CalendarEvents,mcp__FactSet__FactSet_GlobalPrices,mcp__FactSet__FactSet_Ownership,mcp__FactSet__FactSet_Fundamentals,mcp__Insider_Score__future_earnings_dates,mcp__Insider_Score__stock_lockups,mcp__Insider_Score__tenb5_plans,mcp__Insider_Score__get_company_events,mcp__Insider_Score__get_10kq_cover_page_data,mcp__Insider_Score__pressrelease_headlines,mcp__Insider_Score__search_filings,mcp__Insider_Score__get_filing_content,mcp__Notion__notion-fetch,mcp__Notion__notion-search,mcp__Notion__notion-create-pages,mcp__Notion__notion-update-page,mcp__claude-artifacts__db_get,mcp__claude-artifacts__db_write`.

### 0a. Feedback first, every run
Fetch the feedback page once (it is large: save to a file and extract the toggles). Read **Global Feedback to be read by every agent** and **Catalyst Calendar — feedback** (create nothing if the toggle is missing; note it in Inputs). Any rule dated after this SKILL.md overrides it. Standing Global rules this skill already follows: YYYY-MM-DD dates, bold model-moving figures, five-step dots, label every rate, FactSet GlobalPrices when the comp sheet is unavailable, an Inputs section on every output, and **the Thesis tracker is the only writer of Thesis pages in scheduled or dispatched runs** (see 4b).

### 0b. Precedence
1. Bobby in the current conversation.
2. Dated Named Overrides in this skill (none yet).
3. Feedback toggles (Global, then this skill's), which govern retrieval, layout and formatting.
4. This SKILL.md.
A toggle rule that conflicts with a higher rule is reported under Inputs → Conflicts and the higher rule wins.

### 0c. Why there is no Datapoint Filter or Supabase step
Catalysts are dated calendar facts and share counts, not research_evidence datapoints: they fail the filter's admission test by design (launches and roadmaps are excluded) and would expire within a year. They are stored on the Tech Daily Stocks tab and the thesis page instead. If a run turns up a real datapoint (a new guide, a customer win), hand it to the digest that owns it; do not load it from here.

### 0d. Token estimate
Keep a running tally from skill load: input ≈ characters ÷ 4 for prose, ÷ 3 for tables, JSON and number-dense output; count tool calls. Report it, always labelled est., in the page footer and the last chat line: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.

### 0e. End to end
Run every step in one turn: sources → sizing → Anthropic Output page → thesis toggle or inbox → Tech Daily → chat. In window mode publish the Anthropic Output page after the first ten tickers (checkpoint), then update it. The only stop is a conflict that needs Bobby (for example two filings giving different lock-up dates).

The question Bobby is answering: **what is coming, when, and how many shares can hit the tape around it?** One row per catalyst, one table per ticker, sorted by date. Every row carries a date (or a quarter when that is all anyone knows) and, where shares can move, the overhang size.

Two modes:
- **Ticker mode** (default): one or more tickers, the next 365 days. Builds or refreshes the ticker's calendar and writes it to Notion.
- **Window mode** (`portfolio`, `next 30 days`, a list of tickers plus a window): reads each ticker's stored calendar, refreshes the date-sensitive sources, and returns one merged table sorted by date. A ticker with no stored calendar gets a ticker-mode build first.

## 1. Catalyst types and what to capture

| Type | What counts | Overhang to size | Status values |
|---|---|---|---|
| `earnings` | Print date, call, first guide for a new year | none (note consensus bar if known) | confirmed / projected |
| `lockup` | IPO, SPAC, follow-on and M&A-consideration lock-ups (e.g. THL's AMI stock block in LSCC), one row per tranche | shares released in the tranche | confirmed / derived |
| `investor_day` | Analyst or investor day, capital markets day, AGM if it matters | none | confirmed / projected |
| `conference` | Sell-side and industry conferences management presents at | none | confirmed / projected |
| `10b5-1` | Plan adoption, cooling-off end (first possible sale), plan expiry; insider trading window open and close | plan shares remaining (or scheduled shares in the window) | confirmed / derived |
| `index` | S&P 500/400/600, Nasdaq-100, Russell, MSCI, sector ETF adds, deletes and rebalances | estimated index demand (+) or supply (-) in shares | confirmed / projected |
| `product` | Product launch, sampling, mass production, design-win ramp, customer launch the thesis depends on | none | confirmed / guided / projected |
| `regulatory` | Compliance dates, rulings, tariff and export-control deadlines, standards dates (e.g. CNSA 2.0 2027-01-01) | none | confirmed |
| `capital` | Converts, debt maturities, buyback authorisation expiry, ATM, secondary or block expected from a known holder | shares | confirmed / derived |

`status` meanings: **confirmed** = the company, index provider or filing states the date. **guided** = management gave a quarter or half. **projected** = FactSet or our own estimate from history. **derived** = our arithmetic from stated terms (lock-up schedules, trading windows). Never show a projected or derived date as confirmed.

## 2. Sources, in order

Use the SRS sources first (srs-bootstrap rules). Read `references/sources.md` for the exact tool calls and parameters.

1. **Existing record**: Tech Daily `stock_std/<KEY>.catalysts`, the ticker's Thesis - Revised Notion page (Catalysts bullet, Positioning, tenet evidence rows) and any initiation-optimized output. Take every catalyst already written down, with its source.
2. **Earnings, conferences, investor days, AGM**: FactSet CalendarEvents (365-day window), cross-checked with Insider Score future_earnings_dates. Conferences Bobby is attending also sit on the corporate-access Conferences tab.
3. **Lock-ups**: Insider Score stock_lockups covers IPOs and SPACs only. M&A consideration lock-ups, PIPEs and follow-ons come from the merger agreement or registration rights agreement (8-K exhibits, 10-Q subsequent events and equity notes, S-3 resale registration) through srs-documents, and from the deal call. Holder's current stake from FactSet Ownership or the 13F/13D.
4. **10b5-1 and trading windows**: Insider Score tenb5_plans (adoption, cooling-off flag, plan shares, expiry); Form 4s for what has already sold. Trading windows: the insider trading policy (10-K exhibit 19) if it states the rule; otherwise derive open = second full trading day after the print, close = 15th day of the last month of the quarter, and mark derived.
5. **Index events**: provider calendars (S&P DJI quarterly rebalance, third Friday of Mar/Jun/Sep/Dec; Nasdaq-100 annual reconstitution in December; FTSE Russell reconstitution; MSCI quarterly reviews) via web search when not in FactSet, plus broker index-inclusion notes in AlphaSense. Size demand as passive ownership share times shares outstanding (or the broker's estimate, cited).
6. **Product launches and regulatory dates**: transcripts and slides (srs-documents), company press releases (Insider Score pressrelease_headlines), thesis tenets.
7. **Inputs for sizing**: last close and 3-month ADV (FactSet GlobalPrices), basic shares outstanding (FactSet Fundamentals or the latest 10-Q cover).

If a source fails or has nothing, say so in Inputs. Leave the row's date blank rather than guess.

## 3. Size the overhang

Run the bundled script so every run does the arithmetic the same way:

```bash
python3 -I scripts/overhang.py events.json
```

Input and output fields are in the script docstring. It expands a lock-up given as `start` + `pct_per_tranche` + `every_days` (+ `final_date` when the agreement states the full-release date) into one row per tranche with cumulative unlocked `cum_shares`, `cum_pct_so`, `cum_adv_days`, `cum_usd_mm`, accepts fuzzy dates (~2027-02, 3Q27, 2H27) and adds `days_out`, `pct_so`, `adv_days` (shares / 3M ADV) and `usd_mm` at the last close. Show fuzzy dates by their label (`exact=false`), never as an invented day. Rules:
- Lock-up schedules run from the **original locked amount and the closing date** in the agreement. If only the holder's current stake is known, schedule that stake from the most recent release date and say so in the row note.
- A holder who has sold down since the deal (13F/13D/Form 4 shows fewer shares than locked) caps the overhang at what they still hold.
- Flag 🔴 any single date where overhang (tranche, or cumulative unlocked for a holder with block-trade rights) is ≥1% of shares outstanding or ≥2 days of ADV, and any cluster of overhang plus an open trading window within 10 days.

## 4. Output

Scaffold for every output (page, toggle, chat): **Callouts** (🔴 overhang clusters first, then 🟢 positive catalysts, then inflections such as a projected date turning confirmed) → **Key themes** (one line each: what is changing, who buys or sells, sized) → **the table** → **Past 90 days** → **Inputs**.

### 4a. Anthropic Output page (always, first)
Create "<TICKER> Catalyst Calendar — YYYY-MM-DD" (window mode: "Catalyst Calendar — portfolio — YYYY-MM-DD") under the Anthropic Output parent, using the scaffold above and this table, one row per catalyst, sorted by date:

| Date | Days | Type | Catalyst | Status | Overhang (sh) | % S/O | ADV days | $mm | Read | Source |
|---|---|---|---|---|---|---|---|---|---|---|

For lock-up rows show both the tranche and the cumulative unlocked amount (`cum_shares`, `cum_pct_so`): block-trade risk is the cumulative figure. Toggle **Past 90 days**: what happened (stock move, released shares sold or not). Toggle **Inputs**: references read, any that failed, sizing inputs (price, ADV, shares out, dates), gaps, Conflicts. Footer: the token line.

### 4b. Thesis page
- **Interactive run where Bobby asks for it:** write or replace a toggle **🔴/🟢 Catalyst Calendar (as of YYYY-MM-DD)** on the Thesis - Revised page directly after the Summary/Net block (Notion `<toggle>` syntax, never `<details>`), holding the next 12 rows and a mention of the Anthropic Output page. Replace the inline Catalysts bullet with a one-line pointer plus the next three catalysts. Material older than 18 months moves to the page's Old toggle.
- **Scheduled or dispatched run:** do not edit Thesis pages. File one `thesis_inbox` doc per ticker on Tech Daily with `ticker, company, origin:"catalyst-calendar", kind:"catalysts", title, date, section:"Catalyst Calendar", body_md` (the toggle markdown), `source_url` (Anthropic Output page), `sb_ids:[]`, `status:"pending"`, `created`.
- No Thesis - Revised page: the Anthropic Output page is the record; say so.

### 4c. Tech Daily Stocks tab (always)
`db_get stock_std/<KEY>` for the version, then `db_write merge` with `ifVersion`:
- `catalysts`: rows `{id:"cc-<KEY>-<date>-<type>[-<tranche>]", d (sort date), lbl (fuzzy label such as 3Q27, else empty), est (bool, true unless confirmed), ev, why (may hold <b>), type, status, src, dot ("pp","p","","n","nn"), sh, pct_so, adv_days, usd_mm, cum_sh, cum_pct_so}`.
- Keep existing rows the run did not cover (e.g. a tariff decision date or a debt maturity another skill added); replace rows with the same `id`; drop rows more than 90 days past.
- `catalysts_meta`: `{asof, skill:"catalyst-calendar", px, adv3m, so, src}`; `catalysts_page`: the Anthropic Output URL.
The Summary tab's Catalyst calendar section renders these with overhang columns. A ticker without a `stock_std` doc is skipped and listed in Inputs.

### 4d. Chat (both modes)
Callouts, then the table limited to the window asked for (window mode: Ticker column first, whole table sorted by date), links to the Anthropic Output page, thesis toggle or inbox docs and Tech Daily (#stocks/<KEY>/s-sum), then the token line last.

### Example rows (LSCC, 2026-12-24 run)
| Date | Type | Catalyst | Status | Overhang | Source |
|---|---|---|---|---|---|
| 2027-01-01 | regulatory | CNSA 2.0 compliance date | confirmed | - | NSA guidance |
| 2027-01-23 | lockup | THL (AMI sellers) tranche 2 of 4, 25% per 90 days, full release 2027-07-27 | derived | 1.18M sh (2.36M / 1.66% S/O unlocked) | 8-K 2026-05-04 Item 1.01; FactSet Ownership 2026-09-30 |
| ~2027-02 | earnings | 4Q26 print, first 1Q27 guide vs ~$365M consensus | projected | - | FactSet |
| 3Q27 | product | AST1840 eFPGA SoC mass production (with ASPEED) | guided | - | SB 8341 |

## 5. Refresh rules and routine

**Routine:** weekly, Monday, window mode over every Tier 1 and portfolio name in the Companies DB, 90 days ahead. Scheduled runs follow 4b (thesis inbox) and update Tech Daily; the Tech Daily Routines page lists it under skills and, once scheduled, under tasks.

- Re-run ticker mode after each print (new guide, new trading window) and when a filing changes a lock-up or 10b5-1 plan.
- In window mode, re-pull FactSet CalendarEvents with lastModifiedWithin OneWeek for the tickers in scope so moved dates are caught, and promote projected dates to confirmed when the company announces them.
- Move passed rows to Past 90 days; drop them after 90 days.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, table), load the `presentation` skill and apply its output contract and final check. Keep this skill's table columns, toggle order and destinations; presentation governs how it reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) in the Read column of every row, ⚡ for catalysts within 14 days, YYYY-MM-DD dates, and a source on every row. Where this skill and presentation disagree on display, this skill's layout wins.
