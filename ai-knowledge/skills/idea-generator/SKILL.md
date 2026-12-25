---
name: idea-generator
description: Long/short idea generator for Bobby Ashkenazi (SRS). Reads whatever source Bobby points it at (Tech Specialist, Research or SemiAnalysis Outlook folders, AlphaSense, Quartr transcripts and filings, the web, or pasted text, files, URLs and Notion pages), screens every name against his long/short framework (rate of change, what consensus misses, asymmetry, catalysts, moat) and the $75mm liquidity gate, checks numbers against his Master Comps trading comps file, overlays technicals from his Bloomberg chart packs, and publishes a bullet Notion page under Anthropic Output ranked into Most Exciting, Contrarian and Good Longs and Shorts plus Callouts. Use whenever Bobby says "run idea gen", "generate ideas", "find me longs/shorts", "any ideas in [source]", "idea gen on [folder/link/theme/my charts]", or asks for new long or short ideas from any source, even without saying "idea generator".
---

# Idea Generator

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


Bobby wants new long and short ideas, judged the way he judges them. The source changes from run to run; the
framework does not. Read `references/framework.md` before classifying anything; it is his thinking in his words,
and every tier on the page comes from it. Read `references/sources.md` for how to fetch the source he named.

The standard is high. An idea needs a mechanism and a reason the market is wrong. "The industry is attractive" or
"the stock is cheap" alone is not an idea. Empty sections are fine; padded ones are not.

## Run cost tally (every run)

Keep a running token estimate from the moment this skill loads. Count every tool call (N). **In:** add each tool
result and file read at characters ÷ 4 (prose) or ÷ 3 (tables, JSON, numbers). **Out:** add everything written
(tool inputs, page bodies, chat). Round to the nearest 1k (0.1k under 10k). Report it in the page footer and as the
last line of the chat reply:
`Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`

## Fixed references

- **Output parent (Anthropic Output):** page ID `33ba883333de80a6ab40d2ed18985f31`
- **Companies DB:** `collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87` (Company, Ticker, Sector, Tier)
- **Feedback page (OpenClaw Agent Feedback):** `33aa883333de817c853ef25feefea41d`
- **Trading comps (numbers):** newest `Master Comps MM.DD.YY.csv` in
  `C:\Users\bobby.ashkenazi\OneDrive - SRS Investment Management, LLC\Trading comps` (OneDrive `Trading comps`)
- **Chart packs (technicals):** Bloomberg chart-pack PDFs in
  `C:\Users\bobby.ashkenazi\OneDrive - SRS Investment Management, LLC\Charts` (OneDrive `Charts`), one theme
  basket per PDF, two charts per page
- **Scripts:** `scripts/parse_comps.py`, `scripts/comps_lookup.py`, `scripts/chart_tickers.py`,
  `scripts/technicals.py` (this skill's folder)
- **Scratch:** `/tmp/idea_gen/` with `notes.md` (candidates) and `state.md` (sources, window, items read)

**Comps and charts are data, not sources.** The comps file supplies the numbers (liquidity, valuation,
revisions, price) and the chart packs supply the technical overlay. Neither creates an idea: a stock that is
cheap on the comps or has a nice chart still needs a mechanism and a reason the market is wrong from the
source Bobby named. If Bobby wants ideas from the comps file itself, that is the `comps-screen` skill.

**Precedence:** Bobby in this conversation > the feedback page toggles below > `references/framework.md` and this
file.

## Step 0: Set up

1. **Read the feedback page once** with `mcp__Notion__notion-fetch` on `33aa883333de817c853ef25feefea41d`. The page
   is very large: the result is usually saved to a file, so extract only these toggles by title with a script and
   do not read the rest:
   - **"Global Feedback to be read by every agent"**, sub-toggles only: "Bobby's Investment Philosophy",
     "Investment Criteria", "What is a good long", "What is a good short", "Formatting", "Readability", "Key Files
     to note", "Sourcing". Skip its "Datapoint Filter" sub-toggle; that governs extraction skills, not this one.
   - **"Idea Generator Agent"**: the live master of Bobby's framework. Where it differs from
     `references/framework.md`, the toggle wins; `framework.md` is the fallback copy and also carries the
     Contrarian Short tier.
   - **"Idea Generator — feedback"** (under OpenClaw and Hermes Agent Feedback): standing run rules.
   If a toggle is missing or renamed, say so in the header and continue with `framework.md`. List the feedback
   rules applied in the page header.
2. Resolve the source and window from Bobby's message using `references/sources.md`. If he named no source, ask
   which one, in one line, and stop. Write source and window to `state.md`.
   **Charts only** ("idea gen on my charts"): charts are not a thesis source, so do not build tiers or a page.
   Run Step 0.4 and Step 4b set 2 only (no `--focus`), then reply in chat with the long-side and short-side
   setups (ticker, pack theme, setup line, liquidity), the counts (pack names, in comps, passed liquidity,
   passed pre-screen, not in comps and so not screened), and ask which source to look in for a thesis.
3. Load the Companies DB once (one query: Ticker, Sector, Tier) to `/tmp/idea_gen/universe.md`. It is used for
   tags, not as a filter.
4. **Load the comps file and the chart packs** (recipe in `references/sources.md` → "Data inputs"):
   ```
   python scripts/parse_comps.py "<newest Master Comps csv>" --out /tmp/idea_gen/wb.json
   python scripts/chart_tickers.py <all chart-pack PDFs> --out /tmp/idea_gen/charts.json
   ```
   Record file names and dates in `state.md`. Flag in the header, and keep going, if the comps CSV is more than
   3 trading days old or the chart packs are more than 30 days old (the packs only supply the watchlist; prices
   are always fresh). If either can't be reached, say so in the header and fall back: FactSet for numbers, no
   chart watchlist. Bobby can switch the overlay off with "no charts" or "no technicals".

## Step 1: Gather candidates

Run the source recipe. After each item (email, document, page), append every candidate idea to `notes.md`
before reading the next item, so context stays small:

```
TICKER | long/short lean | one-line claim | driver + magnitude | what consensus misses | catalysts | source (who, date)
```

A candidate is any company where the material says something about **rate of change, estimates, competition,
pricing, share, relevance to customers, or valuation versus fundamentals**. Include read-throughs: a datapoint on
one company can create an idea on a supplier, customer or competitor. Note the read-through explicitly.

Merge duplicates across items: one row per ticker and thesis, listing every source.

## Step 2: Scope and liquidity gate

1. **Sector scope (default):** GICS Information Technology, Industrials, Materials and Energy, plus any name in
   the Companies DB regardless of GICS sector. Bobby can widen or narrow this per run. Use the comps file's
   `gics_sub_industry` (from the lookup below) to decide; any name in the comps file is in scope, since Bobby
   built that sheet around his universe. For names not in it, use FactSet, not memory.
2. **Liquidity:** run `python scripts/comps_lookup.py --wb /tmp/idea_gen/wb.json --tickers <all remaining> --out
   /tmp/idea_gen/comps_hits.json`. For names found, use the sheet's 3-month ADV (`adv_mm`, USD). Only for names
   in `missing`, get 90-day average daily traded value (price × volume, USD) with
   `mcp__FactSet__FactSet_GlobalPrices`, in batches of 10 IDs (multi-day calls fail above about 10, even
   though the tool says 50). For names with both a local
   listing and a US ADR, sum the two and say so. **Cut anything under $75mm on the 3-month / 90-day figure.**
   Record the figure and where it came from (comps or FactSet).

## Step 3: Classify

**External sources only.** Ideas come from the source Bobby pointed at and the numbers check. Never source,
select or rank an idea from Supabase, the Data Tracker, thesis pages, the portfolio or memory. Book context (the
Companies DB tier tags below) is added only after the ranked list is set and never changes the ranking.

For each surviving candidate, apply the tier tests in `references/framework.md`. Write the tier and a one-line
reason into `notes.md`. Place each idea in the highest tier it clearly earns, and only one tier.

- Drop candidates with no identifiable mechanism or no view on what the market misses.
- Tag `Moat: durable / weak / none / unclear` on every idea.
- After ranking (Step 5), tag portfolio context from the Companies DB: `Tier 1 (portfolio)`, `Tier 2`, and so on, or `Not in universe`.
  Flag any short on a Tier 1 name prominently; Bobby needs to see a short case against something he owns.

## Step 4: Numbers check (Amazing and Contrarian tiers only)

Run this only for ideas in Most Exciting Longs, Most Exciting Shorts, Contrarian Longs and Contrarian Shorts. Good
Longs and Good Shorts stay source-based and are labeled `Source-based (not numbers-checked)`. If Bobby says "with
numbers" or "full numbers", run it on every tier; if he says "no numbers" or "quick", skip it.

Per name, pull only what tests the thesis. **Start from the comps file** (`comps_hits.json` from Step 2); it is
Bobby's own sheet, already loaded, and costs no tool calls. Go to other tools only for what it lacks:
- **Revisions (comps):** CY27 EPS 1-week and 4-week, CY26 EPS and sales 3-month, CY27 sales 4-week.
- **Valuation (comps):** CY27/CY28 P/E, CY27 EV/EBITDA or EV/Sales (whichever fits the business), revenue growth
  CY27/CY28, versus the median of Bobby's subsector group in the sheet (`peer_median`, name the group).
- **Price (comps):** 7D, 30D, 90D, YTD and % off the 52-week high.
- **Not in the comps file, from other tools:** the multiple versus its own 5-year average (FactSet); absolute
  consensus levels only when the thesis argues a specific number is wrong (Visible Alpha through `va-financials`,
  FactSet `EstimatesConsensus` as fallback); and every field above for names in `missing`.
- **Contrarian tiers also:** share of Buy ratings (FactSet EstimatesConsensus ratings). For Contrarian Shorts, add
  ownership crowding where available (`mcp__Insider_Score__company_fund_stats`).

Label each figure's source in the Numbers bullet ("comps 11/02" or "FactSet").

Then check the thesis against the numbers:
- A Good/Amazing Long claim that consensus is too low is weakened if estimates have already risen sharply.
- A Contrarian Long must actually be down a lot and cheap; a Contrarian Short must actually be loved.
- If the numbers contradict the thesis, move the idea down a tier or drop it, and say why in one line.

Every number on the page comes from a tool result or the comps file. Never fill a figure from memory; write
"n/a" instead.

## Step 4b: Technicals overlay (every tier)

Bobby keeps Bloomberg chart packs (price with 20/50/150-day moving averages, 52-week high/low, volume). The
overlay reproduces what those charts show, from fresh prices, for two sets of names:

1. **Every idea on the page**, all tiers.
2. **Chart-pack names worth a look:** `python scripts/comps_lookup.py --wb /tmp/idea_gen/wb.json
   --chart-prescreen /tmp/idea_gen/charts.json --focus <tickers on the page, comma-separated> --out
   /tmp/idea_gen/chart_prescreen.json`. It screens pack names that pass liquidity, using the comps file:
   - Long side: near a 52-week high with 30D up and EPS revisions not falling; or 40%+ off the high with a 30D
     bounce of 10%+.
   - Short side: within 10% of the high while CY27 EPS revisions fall 2%+ in 4 weeks; or down 15%+ in 30D, 25%+
     off the high, with revisions negative.
   - Names in the same pack as an idea on this page rank first, so the setups relate to the run's themes. Up to
     10 per side. Drop any already in set 1.
   Pack names not in the comps file are not screened (`not_in_comps`); count them in Inputs.

Pull daily prices once for both sets: `mcp__FactSet__FactSet_GlobalPrices`, `data_type: prices`, `fields:
["price","volume"]`, `currency: USD`, `startDate` 13 months ago, **10 IDs per call** (larger multi-day calls
fail), in FactSet format (`charts.json` has them for pack names; for others use `TICKER-REGION`, e.g. `5803-JP`,
`AIXA-DE`). Results are saved to a file; do not read them into context. Then:

```
python scripts/technicals.py <saved FactSet files...> --charts /tmp/idea_gen/charts.json \
  --themes /tmp/idea_gen/chart_prescreen.json --out /tmp/idea_gen/tech.json
```

The Technicals line uses FactSet USD closes, so its % off the 52-week high can differ from the comps sheet
(Bloomberg, often the local listing). Show each in its own line; if they differ by more than 10 points, say which
listing each is.

Each name gets a `setup` (uptrend, breakout to 52-week high on volume, pullback in uptrend, turning up after a
drawdown, downtrend, broken below the 150-day, range), a direction (+1 / 0 / −1) and a one-line summary.

**How it is used:**
- Never creates, drops or moves an idea between tiers. Technicals alone fail the framework's test.
- **Tiebreaker inside a tier:** when two ideas rank close on the Step 5 criteria, the one whose chart agrees
  (a long with direction +1, a short with −1) ranks higher.
- **Flag disagreement:** a long in a downtrend or a short in an uptrend gets "⚠️ chart against" on its
  Technicals line. Bobby wants to know when he would be fighting the tape.
- **Chart setups, no thesis yet:** set 2 names whose price confirms the screen (direction +1 for a long-side
  name, −1 for a short-side name) go in Callouts: up to 3 long-side and 3 short-side, names related to this run's
  ideas first, each with its pack theme and setup. They are prompts to look, not ideas.

## Step 5: Rank

Within each tier, rank by: size of the change × how badly the market is missing it × asymmetry, with the chart
as the tiebreaker (Step 4b). Section limits:
Most Exciting Longs and Most Exciting Shorts, up to 5 each. Contrarian Longs and Contrarian Shorts, up to 5 each.
Good Longs and Good Shorts, up to 10 each. If a section has nothing, write "None this run."

## Step 6: Write the page

**Title:** `Idea Generator — [source(s)] — YYYY-MM-DD`

**Header (short bullets):**
- Source(s) and window
- Counts: items read / skipped / candidates found / cut for liquidity / cut for scope / dropped for no mechanism
- Numbers check scope (top tiers / all / off)
- Data: comps file name and save date; chart packs (count, chart date); any staleness or fallback flag
- Feedback rules applied, if any

**Sections, in this order:**
1. 🚀 Most Exciting Longs (the Amazing Long tier)
2. 💥 Most Exciting Shorts (the Amazing Short tier)
3. 🔄 Contrarian Longs
4. 🎈 Contrarian Shorts
5. 📣 Callouts
6. ✅ Good Longs
7. ⚠️ Good Shorts
8. 📥 Inputs: every item the run read, one line each (date YYYY-MM-DD, source, author/firm, title, link), plus
   items skipped with the reason; then the comps file (name, save date, rows) and the chart packs (count, chart
   date, names priced). Bobby requires an inputs section on every agent output.

**Each idea (nested bullets):**
- 🟢🟢 / 🟢 / 🔴 / 🔴🔴 **TICKER** (Company) · Tier tag · one-line thesis (two dots when the change is broad or
  structural, one when it is narrower)
  - **Mechanism:** the driver and how it reaches earnings (units × content × share × ASP, operating leverage), with
    the magnitude
  - **What the market misses:** magnitude, duration or profitability, specifically
  - **Valuation / asymmetry:** upside versus downside in one line
  - **Catalysts:** dated where possible, or "No near-term catalyst"
  - **Confirms / Breaks:** the developments that would prove or kill it
  - **Numbers:** revisions, multiple versus its subsector group and history, price moves, Buy % (top tiers only),
    each with its source
  - **Technicals:** ✅ chart confirms / ⚠️ chart against / – neutral, then the `technicals.py` line (setup, vs
    50d and 150d, % off 52-week high, 3-month move and versus its chart pack, volume)
  - **Upside / downside / earnings power:** quantified when the source or the numbers check gives it
  - **Liquidity:** $XXXmm ADV (3M, comps or FactSet) · **Moat:** … · **Source:** firm/author, YYYY-MM-DD, with a
    link to the full pitch (and every corroborating source)

**Callouts (3–8 bullets):** themes appearing across several ideas; natural pairs (long X / short Y on the same
driver); read-throughs worth tracking; shorts against Tier 1 holdings; strong ideas cut for liquidity, labeled
"Below liquidity"; sources that conflict on a key number; and, last, **Chart setups, no thesis yet** (Step 4b),
one nested bullet per name: ticker, pack, setup line.

**Format rules** (from the Global Feedback "Formatting" and "Readability" toggles; the live toggles win):
- Bullets only, no tables or prose paragraphs. Use tickers, not company names, after first mention.
- Bold section headers, dates, tickers and every model-moving figure, plus the thesis-critical phrase, not just
  the number.
- Dates YYYY-MM-DD everywhere.
- Within each section, newest ideas first when two ideas rank close.
- If sections are toggles, nest each `<details>` block one tab inside its `## Section {toggle="true"}` heading.
- Footer only (never in the title): the run cost tally line.

## Step 7: Publish and reply

Create the page with `mcp__Notion__notion-create-pages`, parent
`{"type":"page_id","page_id":"33ba883333de80a6ab40d2ed18985f31"}`. If the content is too large for one call,
create it with the header and the first two sections, then add the rest with `mcp__Notion__notion-update-page`.

Reply in chat once, at the end: the Most Exciting Longs and Shorts as one line per ticker, the Callouts, a link to
the page, and the run cost tally line. If the source produced no qualifying ideas, do not create a page; say so in
chat with the counts from the header.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
