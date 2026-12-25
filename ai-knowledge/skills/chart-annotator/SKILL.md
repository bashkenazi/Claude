---
name: chart-annotator
description: Stock chart annotator for Bobby Ashkenazi (SRS). Draws a 2-year price chart with earnings prints, key events and consensus estimate revisions overlaid, picks the handful of events that actually moved the stock and pins each to its cause in hard numbers (beat, guide, new disclosure, analyst day, inflection, M&A, broker call, peer read-through), splits the total move into earnings days versus between prints, and lists the big days we could not explain. Use whenever Bobby says annotate the chart, annotated chart, what moved the stock, why did it go up or down, explain the move, chart with events, earnings day vs between, attribution of the move, or big unexplained days, for any ticker. Complements meta-technicals, which covers only trend and positioning.
user-invocable: true
argument-hint: "TICKER [years=2] [bench=SOXX]"
---

# Chart annotator

Bobby wants to see, on one page, **why** a stock is where it is: which few events moved it, the
numbers behind each, how much of the move came on earnings days versus between them, and which
big days nobody can explain. Numbers carry the page; words are only the 2-3 bullets under each event.

Data routing follows `srs-bootstrap`. Every figure on the page must match what a tool returned.

## Fixed references

| What | Where |
|---|---|
| Feedback page (read first) | Notion `576c595f491082d689e581151461103e`: the Global toggle and the chart-annotator toggle |
| Run output parent | Notion Anthropic Output `2d0c595f4910838a82bf0110e2694937` |
| Thesis filing | Bobby Tech Daily artifact `https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc`, collection `thesis_inbox` |
| Companies DB | `collection://dafc595f-4910-83ae-854b-87195fe454aa` |
| Chart page | apps.srsinvest.com `s3-browser/personal/<me>/chart-annotator-<ticker>/index.html` (+ `.srsdoc`) |

Load the tools in one ToolSearch batch at the start: FactSet GlobalPrices, CalendarEvents,
EstimatesConsensus; SRS MCP va_company_data, alphasense_genai, s3; Notion fetch and create-pages;
claude-artifacts db_write.

## Step 0. Feedback first, and precedence

Read the feedback page before anything else (Global toggle, then this skill's toggle). Dated rules there
override this file. Precedence: Bobby's instruction in the run > dated feedback rules > this file. Feedback
controls retrieval, layout and formatting only. The Datapoint Filter and the Supabase auto-load do not
apply: this skill extracts no datapoints. It is on demand, not a routine, so it adds nothing to the Tech
Daily Routines tab. Keep a running tally of tool calls for the token line.

## Step 1. Prices, prints, revisions

| Data | Source |
|---|---|
| Daily adjusted close, 2 years (plus 5 trading days before the start) | FactSet GlobalPrices |
| Benchmark, same dates | FactSet GlobalPrices: SOXX US semis and hardware, IGV US software, SPY other US, EWT Taiwan, EWY Korea, EWJ Japan, VGK Europe (same map as meta-technicals) |
| Earnings dates and timing (before open / after close) | FactSet CalendarEvents; fallback Insider Score get_company_events, or the call time on Quartr via `srs_documents`. Unknown timing is allowed: the script then uses a 2-session window |
| Consensus history (weekly or daily): FY+1 and FY+2 EPS, and revenue for the metric that drives the stock | FactSet EstimatesConsensus |
| Actual vs pre-print consensus, guide vs consensus, KPIs | `va-financials` skill, Visible Alpha |

Write `prices.csv` (date,close,bench), `earnings.json` ([{date, timing bmo|amc|unknown, label like Q2 FY25}])
and `revisions.csv` (date plus one column per consensus series, named like `FY26 EPS`) to the scratchpad.

## Step 2. Scan (script)

```bash
python3 scripts/annotate.py scan --prices prices.csv --earnings earnings.json --out scan.json
```

This computes, with log returns so the pieces add up: the earnings-day vs between-prints split (raw and
versus the benchmark, beta fitted on non-earnings days), each print's reaction (stock, benchmark,
abnormal), and the **big non-earnings days**: abnormal move at least 2.5 sigma and at least 4%, top 15.
Read `scripts/annotate.py` from the installed skill folder or with `skills_manager view`, owner
`private:bobby-ashkenazi`, name `chart-annotator`; install matplotlib and pandas if missing.

## Step 3. Find the cause of every big move

The candidate list is every print plus every big day from the scan, plus scheduled events found in
Step 1 sources (analyst or investor day, guidance update, M&A, offering, CEO or CFO change) even if the
day was under the threshold. For each candidate, check in this order and stop when the cause is clear:

1. **Company**: Insider Score pressrelease_headlines and search_filings (8-K) for that day and the evening
   before; `srs_documents` for the transcript, release or deck (earnings, analyst day, conference talk).
2. **Street**: `alphasense_genai` for broker notes, rating and price-target changes dated that day or the
   next morning.
3. **Peers and sector**: same-day returns of 3-5 closest peers and the benchmark (FactSet GlobalPrices).
   A peer moving the same way by at least half the stock's abnormal move on its own news is a peer
   read-through: name the peer and its number.
4. **Web**: news search for the ticker and the date.

A day is **unexplained** only after all four come back empty. Record what was checked in `searched`.

## Step 4. Pick the events that matter

Callouts are the **4 to 10 events with the largest abnormal moves** that have a clear cause, in date order.
Merge consecutive days with one cause into one event (sum the move). An earnings print whose abnormal move
is smaller than the median print move does not get a callout; it still shows as a tick on the chart.

For each callout, decide what actually moved the stock, then fill the card with the numbers for that
driver only. Pick 2-4 numbers from this table; each is `metric actual vs comparator (delta)`:

| Driver | Numbers to show |
|---|---|
| Beat | The one or two metrics the stock trades on: actual vs pre-print consensus, % surprise |
| Guide up or down | Next quarter or FY guide midpoint vs consensus (%) and vs prior guide |
| Inflection | Growth or margin now vs last quarter (pts change), y/y |
| New disclosure | The new number (backlog, attach rate, customer count, unit economics) and what it implies vs consensus |
| Analyst or investor day | Long-term targets vs consensus for that year (revenue, margin, EPS) |
| M&A or capital action | Price, multiple, accretion, size vs market cap |
| Broker call | Rating and PT change, the one number in the note that drove it |
| Peer read-through | Peer's number and the peer's move |
| Macro or sector | Benchmark and sector move that day |

Always add the **estimate revision** line when FactSet has it: FY+1 (and FY+2 if it moved more) EPS
consensus % change over the 10 trading days after the event.

Then 2-3 bullets, each at most 15 words, each carrying a number, each a reason the stock moved. Nothing
that would only belong in a full earnings review (segment tables, every line item, housekeeping).

Example card (this is the whole card):

```
2 · 2025-08-07 · Q2 FY25 beat and raise · +19.8% (abn +18.9%)
Rev $1.61bn vs $1.48bn (+9%) | FY guide $6.4bn vs $5.9bn (+8%) | FY26 EPS cons +18% in 10d
- Third hyperscaler qualified, two quarters ahead of plan
- Backlog $9.1bn, 2x y/y
```

Write `events.json`: one object per callout
`{date, kind, title, move_pct, abn_pct, numbers: [...], bullets: [...], status: "explained"}`, and one per
unexplained big day `{date, move_pct, bench_pct, abn_pct, status: "unexplained", searched: "..."}`.
`date` is the first reaction session, so the marker sits on the move. `kind` is one of earnings, guide,
analyst_day, disclosure, mna, broker, peer, macro, other.

## Step 5. Render

```bash
python3 scripts/annotate.py render --prices prices.csv --scan scan.json --events events.json \
  --revisions revisions.csv --ticker TICKER --bench SOXX --png chart.png --html page.html
```

The page, in this order: KPI row (total, earnings days, between, share on earnings days, vs benchmark);
the chart (price on log scale with benchmark rebased, a tick and % move at every print, numbered
green or red markers for callouts, grey ? markers for unexplained days; consensus revision panel;
cumulative earnings-day vs between-prints panel); the callout cards; the earnings-vs-between waterfall
and print table; the unexplained big days table with what was searched.

Look at the PNG before publishing: markers on the right days, no label collisions you can fix by
merging events, revision panel present.

## Step 6. Publish, file and reply

Run it end to end in one turn. Publish in this order, so a failure later still leaves output:
1. **Checkpoint:** `page.html` plus a `.srsdoc` sidecar to apps.srsinvest.com through the `apps-dashboarding`
   skill (static, personal folder), unless Bobby names another destination; run `s3` `check`.
2. **Anthropic Output page:** a Notion child page `TICKER · Chart annotator — YYYY-MM-DD` with this scaffold:
   the token line, the headline numbers, **Callouts** (most positive, most negative, inflection), **Key themes**,
   the earnings-vs-between table, the event cards, unexplained days, and **Inputs** (references read,
   failures, rule conflicts, caveats such as the NTM roll effect and broker-derived VA KPIs).
3. **Thesis page:** do not write it. Per the Global rule the Thesis tracker is the only writer, so file one
   `thesis_inbox` doc (ticker, company, origin `chart-annotator`, kind `chart_annotation`, title, date,
   section `Stock / Chart`, body_md as a dated toggle, source_url = the Notion page, sb_ids [], status
   `pending`, created). The tracker moves material older than about 18 months to the Old toggle. Write the
   thesis page directly only when Bobby asks for it in the run.

Token line, on the Notion page and at the end of the reply:
`Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`

Reply in chat with exactly:

```
TICKER, 2y: +X% (benchmark +Y%). Earnings days +A%, between prints +B% (A% of the move on N prints).
Biggest drivers: 1) date, title, move; 2) ...; 3) ... (top three by abnormal move)
Unexplained: N days (dates and moves), or none.
Links: chart page, Notion page.
Token line.
```

Apply the `presentation` skill's rating dots to the event cards and its link rules;
this skill's layout and length limits win wherever the two differ.

## Rules

- Numbers first. A card without at least two hard numbers is not finished; go back to Step 3.
- Use Visible Alpha for the actual-vs-consensus figures and FactSet for revision history, not figures
  quoted in broker notes or transcripts.
- Explain the move, not the quarter: if the stock rose on a guide despite a miss, the card leads with the guide.
- Report what happened; no price targets or predictions.
- Colour markers and cards by the abnormal move, not the raw move (a +7% day that lagged SOXX by 8 pts is red).
- NTM EPS changes over 2 weeks include the rolling-window effect; say so in Inputs.
