---
name: thirteenf-tracker
description: 13F conviction tracker for Bobby Ashkenazi (SRS). Pulls the last 4 quarters of 13F holdings from InsiderScore for his ~57 tracked tech and growth hedge funds (Tiger, Coatue, Altimeter, D1, Atreides, Situational Awareness, Viking, Lone Pine and the rest), finds the biggest price-neutral conviction buys and sells, the names most funds are buying, selling and crowding into, and his Tier 1-2 names they moved on, and refreshes the 13F tab of Bobby Tech Daily with recommendations, per-quarter drop-downs, filters and a page per fund. Use whenever Bobby says run 13F, run the 13F tracker, 13F tracker, 13Fs are out, what did the hedge funds buy or sell, what are Tiger or Coatue or Atreides buying, biggest 13F changes, hedge fund crowding or consensus longs, or asks what his tracked funds did last quarter, even if he names only one fund or one ticker. Not for one company's full holder list or insider Form 4 trades.
user-invocable: true
argument-hint: "[quarter] [fund or ticker]"
---

# 13F Conviction Tracker

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Bobby wants the signal, not the full 13F: **which positions funds changed with conviction, and what the group has in common**. A fund nudging a 0.3% position is noise; a fund taking a new 6% position, or exiting a top-5 holding, is signal. Every number on the page should help him see that quickly.

Output: the **13F tab of Bobby Tech Daily**, refreshed each run (Step 6 has the details). It is a static snapshot that Bobby can filter and sort, with five sub-tabs:

- **Summary**: the recommendations, then one drop-down per quarter with its biggest changes.
- **Conviction moves**: every move, with a filter on the minimum move size (default 3pp).
- **Consensus**: crowding, buyers vs sellers, and the 4-quarter trend.
- **Out of consensus**: names held by few tracked funds (default 3 or fewer) but at a large weight (default 5%+) in one book, each tagged building, long-held, discovered or abandoned.
- **Funds**: click a fund for its biggest changes, largest positions and weight history.

Estimated cost per run is about 2.5M tokens, almost all of it the 8 parallel fetch workers (about 300 InsiderScore calls, about 15 minutes). Report it in the footer. Run it once a quarter after the 13F deadline, and optionally again about 2 weeks later to catch late filers.

## Files

- `references/listings.csv` — confirmed IPOs and spin-offs (ticker, listing quarter), plus long-listed names already checked (`none`).
- `references/funds.csv` — the fund universe: name, SEC CIK (= InsiderScore `rptcik`), group (`core` = Bobby's list, `added` = suggested additions he approved), manager note, flags (`high_turnover`, `check_filing`). To add or remove a fund, edit this file only.
- `scripts/analyze.py` — computes moves, cross-fund stats and fund pages from the raw extracts; prints a digest to write the summary from.
- `scripts/build_artifact.py` + `assets/template.html` — builds the page.

Funds Bobby listed that have **no usable 13F filer** (checked Nov 2026 in InsiderScore and Canary): Turion, CastleRock, Vara (no filer found), Boardman Bay (CIK 1602987 returns nothing for any quarter) and Tybourne (CIK 1553936 is a different, biotech book). They are likely sub-threshold or file under another name. Leave them out unless Bobby gives a filer name.

## Step 1 — Set the window

13F-HRs are due 45 days after quarter end (around Feb 14, May 15, Aug 14 and Nov 14). The latest quarter is the most recent one whose deadline has passed. Late filers trickle in, so a fund missing the latest quarter shows as not filed rather than being dropped.

The window is the latest 4 quarters plus the quarter before them. For example, in Nov 2026 the window is Q3'25, Q4'25, Q1'26, Q2'26 and Q3'26. The earliest quarter is only the base for the first quarter's changes, and is not shown.

Create a run directory: `/home/claude/13f-run/` (or the scratchpad), with `raw/` inside.

## Step 2 — Coverage tiers (for "my coverage" flags)

Query the Notion Companies DB (`collection://dafc595f-4910-83ae-854b-87195fe454aa`) for every ticker and its Tier. Write the result to `<run>/coverage.json` as `{"NVDA": 1, ...}`. If Notion isn't reachable, write `{}` and say so in one line at the end; the page still works without coverage chips.

## Step 3 — Fetch holdings (parallel workers)

The source is InsiderScore `get_fund_holdings`, which SRS routes ownership data to. One call returns one fund-quarter as compact CSV:

```
ticker,quarter,instrument_type,shares,value,shares_pctchange,value_pctchange,pctportfolio,pctoutstanding
```

The call takes `rptcik` (the CIK as an integer, no leading zeros) and `quarter` in `Qx'YY` form. Liquidated positions come back with `shares` 0 and `shares_pctchange` -100. A new position shows `shares_pctchange` 0 and `value_pctchange` 0.

About 60 funds × 5 quarters is about 300 calls. Big books (Baron, Gilder Gagnon, Sands, Sequoia) return hundreds of rows. Doing all of that in one context would crowd out the analysis, so split the funds into 8 batches and spawn 8 `general-purpose` workers in one turn, with `run_in_background` left on. Give each worker this brief, filled in:

> Fetch 13F holdings from InsiderScore and save them to files. Load the tool first: ToolSearch "select:mcp__Insider_Score__get_fund_holdings". For each fund below and each quarter in [Q3'25, Q4'25, Q1'26, Q2'26, Q3'26], call get_fund_holdings(rptcik=<cik as integer>, quarter=<quarter>).
> Write one file per fund, `<run>/raw/<cik>.csv`, with header `quarter,ticker,instrument_type,shares,value,shares_pctchange,value_pctchange,pctportfolio`. Copy the values exactly as returned; never round or retype numbers from memory.
> Keep a row if `pctportfolio` >= 0.25 OR `shares` is 0. Drop the rest; they are below anything Bobby cares about.
> If a quarter returns no holdings or an error, write one row `<quarter>,__NOFILING__,,,,,,`.
> If a fund's CIK returns nothing for every quarter, try the alt CIK in its note, if there is one.
> If a result is too large to come back inline and is saved to a file instead, filter that file with a short Python script (read the numbers only to apply the keep rule, copy the text unchanged) rather than retyping it.
> Reply with one line per fund: name, rows written per quarter, any errors.
> Funds: <name — cik>, ...

When all workers are back, check that every fund has a file. Re-run any fund that failed.

## Step 4 — Analyse

```
python <skill>/scripts/analyze.py <run> <skill>
```

**How a move is measured.** `flow` is the shares bought or sold, valued at quarter-end prices, as a percentage of the larger of the fund's prior and current 13F book.

- Valuing at quarter-end prices means a stock that ran 40% doesn't look like a buy.
- Using the larger book means a fund that shrank or grew 10x doesn't show 150pp moves.
- An exit is the prior position's value.

**New listings.** `references/listings.csv` holds confirmed IPOs and spin-offs, with their listing quarter. A new position in one of them, in that quarter, gets a "new listing" chip, because it is usually a pre-IPO stake becoming public (SpaceX, Cerebras in 2026), not open-market conviction. Say so when citing it.

The 13F data can't tell a listing from several funds discovering an old stock, so the digest prints LISTING CANDIDATES: names 3+ funds opened in a quarter that aren't in the file yet. For each candidate:

1. Check its listing date (web search, or InsiderScore `get_company_info` for the name).
2. Add a row to `references/listings.csv`: the listing quarter for a real IPO or spin-off, or `none` for a long-listed stock. `none` keeps it from being re-checked.
3. Re-run the analysis.

When the run is done, save the updated listings.csv back to the skill.

The data keeps moves of 0.5pp or more, and the page defaults to showing 3pp and up. A fund is a "buyer" or "seller" of a name at 1pp or more.

Options (puts and calls, reported at notional) are kept out of every ranking and shown only on fund pages.

Read the printed digest and its WARNINGS. A fund-quarter whose kept weights sum to under 70% probably lost rows in the fetch, so re-fetch it before going on.

## Step 5 — Write the recommendation summary

Write `<run>/summary.json`:

```json
{"headline": "2-3 sentences: the single most important thing these funds did in the latest quarter and what it means for Bobby's book.",
 "recs": [{"kind": "long|short|watch|theme", "title": "...", "text": "2-3 sentences with the evidence: which funds, how big, how persistent.", "tickers": ["..."]}],
 "quarters": {"3Q26": "one line: what defined that quarter", "2Q26": "...", "1Q26": "...", "4Q25": "..."}}
```

The page builds a "Your coverage this quarter" table under the recs on its own: every Tier 1-2 name that 2+ funds moved on, with net move, trend and the biggest movers. So the recs don't need to list coverage names one by one. Use them for the interpretation.

Write 5-8 recs. Rank them by how actionable they are for a semis/tech PM, not by size alone. Things worth calling out:

- **Emerging conviction**: 3+ funds new or adding ≥3pp in the same quarter, or a name bought for 2+ quarters running (`persist` ≥ 2), especially by funds known for that space (Atreides on semis, Situational Awareness on AI infrastructure).
- **Distribution**: several funds exiting or cutting a consensus name. Say whether it is a crowded long being unwound, and what that means for the stock.
- **Crowding risk**: names that sit in the top 10 of many books. Flag them as a positioning risk, especially when buyers have dried up while holders stay high.
- **Coverage overlap**: Tier 1-2 names (Bobby's portfolio and watch list) that these funds are buying or dumping. This is the most directly useful line for him, so lead with it when it exists.
- **Lone big bets**: a single fund putting ≥8pp into a name. Mention it only if the fund is credible in that space.
- **Out of consensus**: from the digest's OUT OF CONSENSUS block. Write one rec on the names that matter for a tech/semis PM: Tier 1-2 names first, then ones held by a fund credible in that space. Read the tags:
  - building plus abandoned: one fund doubling down as others leave.
  - long-held: a multi-quarter thesis.
  - discovered: others starting to follow.

Treat moves by `high_turnover` funds (Atika) as noisier and say so in the rec. Keep every number you cite exactly as the digest shows it. Don't infer motive; describe what the filings show and what it implies.

## Step 6 — Build and publish

```
python <skill>/scripts/build_artifact.py <run> <skill> "YYYY-MM-DD HH:MM ET" "~2.5M"
```

The script writes `<run>/site/index.html`, `<run>/site/data.json`, and `<run>/site/embed/index.html`. The embed file is the same page as a full HTML document.

**Where it lives.** The tracker is the **13F tab of Bobby Tech Daily**, https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc. Tech Daily's 13F tab frames two files published beside its main page:

- `13f/index.html`, which is the embed file.
- `13f/data.json`.

The main page is about 16MB, at the publish limit, so never put the tracker inline in it.

To refresh the tab:

1. Read Tech Daily with the Artifact tool (`action: "read"`, `url` above). The result names the saved file holding the full current page. Other routines update Tech Daily throughout the day, so always start from this fresh read, never an older copy.
2. Copy that saved file to `<run>/td/index.html` unchanged. Copy the embed file to `<run>/td/13f/index.html` and data.json to `<run>/td/13f/data.json`.
3. Publish with `url` = Tech Daily, `file_path` = `<run>/td/index.html`, and `files` = `{"13f/index.html": "<run>/td/13f/index.html", "13f/data.json": "<run>/td/13f/data.json"}`. Don't pass `capabilities`, so the page keeps its own. The source paths must sit under the working directory, so run from `<run>/td`.
4. If the publish reports a conflict, re-read, re-copy the main page from the new read, and publish again.
5. Update the tab's "Updated" date. It is the `'13f'` entry in Tech Daily's `const UPD = {` block. Change the `t:` date in the copied main page before publishing, and touch nothing else in the main page.

If Tech Daily's 13F tab is missing (someone rebuilt the page), re-add it:

- A nav link `<a href="#13f">13F</a>` after the Mgmt & insiders link.
- A view `<div class="view" data-view="13f" id="v-13f"></div>`.
- `'13f'` in `VIEWS`.
- A `render13f` that sets `#v-13f` to an iframe of `13f/index.html`, registered in `R`.

If Bobby asks about one fund or one ticker, still refresh the full tab, then answer his question in the reply from data.json.

## Step 7 — Report

Keep the reply short. Say whether the run was clean (funds fetched, any not filed or failed), then give 2-3 lines with the sharpest callouts from the summary. Point Bobby to the 13F tab of Tech Daily; don't paste the URL or recap the steps.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
