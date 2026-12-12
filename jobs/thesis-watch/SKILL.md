---
name: thesis-watch
description: Thesis watch for Bobby Ashkenazi (SRS). Ties every thesis claim (the META thesis-owner tenets, plus key variables from a deep dive) to one number we can check, with a green and a red threshold, a data source, a check cadence and kill criteria for the position; checks them, records the reading and its history in the Tech Daily tw_claims collection (the "Thesis watch" sub-tab on each Stocks page), and messages Bobby on Slack only when a claim changes state or a kill criterion trips. Use when Bobby says thesis watch, watch my theses, set up tripwires, kill criteria, is the thesis on track, run thesis watch on X, seed thesis watch, or for the scheduled weekday check; also called by initiation-optimized and meta-thesis-owner after a thesis changes.
user-invocable: true
argument-hint: "[check|seed] [tickers|portfolio]"
---

# Thesis watch

The META thesis owner judges each tenet from the documents that arrive. Thesis watch adds the missing half: **a
number for each claim, checked on a schedule, with thresholds set in advance**, so a thesis is tested by the data,
not only by the next document. It never changes conviction itself; it hands state changes to the thesis owner.

## Where things live

- **Store:** Tech Daily (`https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc`, slug `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`)
  database collection `tw_claims` (not `thesis_watch`, which holds another skill's datapoint items: never write there), one document per Stocks key (`TSM`, `000660-KS`, `3037-TT`), written with the
  claude-artifacts `db_get` / `db_write` tools (always pass `ifVersion` for an existing document). The page shows it as
  "Thesis watch" on each Stocks page (`#stocks/<KEY>/tw`), with a board of all watched names; page code
  `li/tw-tab.js` (repo `jobs/thesis-watch/page/`). Never republish the page to update data.
- **Inputs:** `meta_thesis/<KEY>` (tenets, conviction, stance, street and numbers blocks, scorecard), the deep dive's
  key variables (`stock_deep/<KEY>` tab `init`), and the data sources below.
- **Universe:** the portfolio = the documents in `meta_thesis`. Other names only when Bobby asks or a deep dive seeds them.

## Document shape (`tw_claims/<KEY>`)

```json
{"company": "TSMC", "bbg": "2330 TT", "stance": "Long · conviction 8/10 (META thesis owner, YYYY-MM-DD)",
 "as_of": "YYYY-MM-DD", "cadence": "weekdays 07:40 ET; ...", "updated_by": "thesis-watch check YYYY-MM-DD",
 "claims": [{"id": "TSM-1a", "tenet_n": 1, "title": "<tenet title as in meta_thesis>", "conviction": 8,
   "metric": "TSMC monthly revenue, y/y, 3-month average", "unit": "% y/y, NT$ revenue (MOPS)",
   "direction": "higher_better | lower_better", "green": 25, "red": 15, "green_txt": "+25%", "red_txt": "+15%",
   "latest": {"v": 59.4, "txt": "+59.4%", "d": "2026-11"}, "prev": {"v": 56.0, "txt": "+56.0%", "d": "2026-10"},
   "status": "strong positive | positive | neutral | negative | strong negative", "prev_status": "...",
   "changed": "YYYY-MM-DD (date the status last changed; empty if never)", "next_check": "YYYY-MM-DD",
   "cadence": "monthly (MOPS, by the 10th)", "source": "...", "source_url": "...",
   "why": "one line: what the reading means for the claim, exact numbers", "history": [{"d": "2026-10", "v": 56.0}]}],
 "kill": [{"text": "...", "tripped": false, "now": "...", "d": "YYYY-MM-DD", "source": "..."}],
 "gaps": ["Tenet N (...): why no number yet, and what would be one"]}
```

`history` keeps the last 24 readings. Keys starting `_` are reserved (`tw_claims/_config` holds Bobby's Slack user id).

## Status rule

For `higher_better` (mirror it for `lower_better`):
- reading ≥ green → positive; ≥ green + ½·(green − red) → strong positive
- reading ≤ red → negative; ≤ red − ½·(green − red) → strong negative
- otherwise neutral.

A state change is any change of `status` between runs. A kill criterion trips when its condition is met on the
latest data; it is a fact, not a judgement.

## Seed (mode `seed`, or a name with no document)

For each tenet in `meta_thesis/<KEY>` (and each deep-dive key variable not covered by a tenet):
1. **Pick 1-2 numbers** that would move first if the claim were wrong. Prefer, in order: the company's own monthly
   or weekly data (Taiwan MOPS, Korea customs), consensus for the line the claim is about, a supply-chain read-through
   (label it "Read-through"), an alt dataset (the meta-altdata catalog), price-based only as a last resort.
   No number that can be checked at least monthly → write a `gaps` line instead. Never invent a series.
2. **Set thresholds before reading the latest value**, from what the thesis needs (e.g. the CAGR it assumes, the
   gap to consensus the house view requires). Write the reasoning in `why` on the first run.
3. **Kill criteria:** two or three per name, the readings that would make Bobby exit (from the thesis page's bear
   case or "what would change my mind"; if none is written, propose them and mark the document `"kill_proposed": true`
   so the card shows them as proposals until Bobby confirms).
4. Read the latest value and up to 12 past readings for `history`; set `status`; leave `changed` empty.
Report the seeded claims, thresholds and gaps to Bobby for confirmation; thresholds are his call.

## Check (mode `check`, default; scheduled weekdays 07:40 ET)

1. `db_list` `tw_claims` (as_file) and `meta_thesis`. Skip claims whose `next_check` is in the future unless the
   source has published since (`latest.d` older than the source's newest period).
2. Pull the readings (sources below), one batch per source, aggregated in SQL; save raw pulls under
   `<scratchpad>/thesis-watch/<date>/`.
3. For each claim: append to `history` when the period is new, move `latest` to `prev`, recompute `status`, set
   `prev_status`, `changed` (today when status changed), `next_check`, `why`. Re-test kill criteria.
4. Write each changed document with `db_write` `set` and its `ifVersion` (re-read and retry once on a version refusal).
5. **Alerts, only on a state change or a tripped kill criterion:**
   - Slack DM to Bobby (`slack_send_message` to the user id in `tw_claims/_config`; if missing, find him with
     `slack_search_users` and store it). One message per run, not per claim:
     `⚡ Thesis watch YYYY-MM-DD` then one line per change: `🔴 TSM · Tenet 1 (AI demand CAGR): TSMC rev 3mma y/y +12.0% (Nov-26) crossed red +15% (was 🟢 +24.0%) · source` and a link to `#stocks/<KEY>/tw`.
   - A META task for the thesis owner, through the meta-manager contracts (`references/meta-contracts.md` of
     meta-manager; skills_manager view owner private:bobby-ashkenazi): kind `thesis_watch`, priority 1 for a kill
     criterion or a move to negative, else 2.
6. Chat reply (or the scheduled run's report): names checked, state changes with dots, kill criteria tripped, sources
   that failed. No message to Bobby when nothing changed.

## Sources (SRS first; see the meta-altdata skill's `references/altdata-catalog.md` for exact queries)

| Data | How |
|---|---|
| Taiwan monthly revenue (2330, 3037, 2383 and supply-chain nodes) | SRS MCP `s3` download `ai/taiwan_monthly/data.json`: `series[<code>]` → months, revenue_ntd, yoy_pct, yoy_3mma_pct (fractions) |
| Korea memory exports (DRAM, flash, unit values, Hynix vs Samsung fab regions) | `s3` `ai/korean_memory/insights.json` and `spec.json` |
| Consensus (revenue, margin, EPS, segments, KPIs) | `meta_thesis` street and numbers blocks when under 7 days old; else FactSet EstimatesConsensus or `va_company_data` (va-financials skill) |
| Consensus revision history, prices, stock signals | Snowflake views `SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_FWD` and `LI_BT_P`; Tech Daily `li/bt.json` |
| Alt data (ETR, Revelio, RepVue, SimilarWeb, YipitData, Ramp, Canary) | per the meta-altdata catalog |
| AI hub series (ai_server_trade, dc_buildout, gpu_spot_rental, openrouter, arr_estimates) | `s3` under `ai/` (read the .srsdoc beside each) |

Exact numbers only, as the tool returned them, with period and unit. A source that fails is reported and the claim
keeps its last reading (its `next_check` moves to the next weekday); never fill a reading from memory.

## Output presentation

Before anything reaches Bobby (chat, Slack), load the `presentation` skill and apply its output contract: takeaway
first with the rating word and dots, ⚡ on changes, YYYY-MM-DD dates, every reading sourced.
