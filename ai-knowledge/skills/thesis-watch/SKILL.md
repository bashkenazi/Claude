---
name: thesis-watch
description: Thesis watch for Bobby Ashkenazi (SRS). Ties every thesis claim (the META thesis-owner tenets, plus key variables from a deep dive) to one number we can check, with a green and a red threshold, a data source, a check cadence and kill criteria for the position; checks them, records the reading and its history in the Tech Daily tw_claims collection (the "Thesis watch" sub-tab on each Stocks page), and messages Bobby on Slack only when a claim changes state or a kill criterion trips. Use when Bobby says thesis watch, watch my theses, set up tripwires, kill criteria, is the thesis on track, run thesis watch on X, seed thesis watch, or for the scheduled weekday check; also called by initiation-optimized and meta-thesis-owner after a thesis changes.
user-invocable: true
argument-hint: "[check|seed] [tickers|portfolio]"
---

# Thesis watch

**SKILL.md version:** 2026-12-12 conventions pass. No feedback rule was folded in, so every dated rule in this
skill's feedback toggles counts as newer than this file (see Precedence).

The META thesis owner judges each tenet from the documents that arrive. Thesis watch adds the missing half: **a
number for each claim, checked on a schedule, with thresholds set in advance**, so a thesis is tested by the data,
not only by the next document. It never changes conviction itself; it hands state changes to the thesis owner.

It runs end to end in one turn: no confirm or "continue" step in Check. The one deliberate stop is the end of Seed,
which reports thresholds and kill criteria for Bobby's confirmation (thresholds are his call).

## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads. It is an **estimate**, so always label it "est.".
Count every tool call (N); **In:** each tool result and file read at characters ÷ 4 for prose, ÷ 3 for tables, JSON
or number-dense output; **Out:** everything written (tool inputs, documents, Slack text, chat) the same way. Round to
the nearest 1k (0.1k under 10k). Report it as the last line of the chat reply or the scheduled run's report:
`Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`. Not in the Slack DM.
Sub-step runs (inside initiation-optimized or meta-thesis-owner) print no separate line.

## Where things live

- **Store:** Tech Daily (`https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc`, slug `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`)
  database collection `tw_claims` (not `thesis_watch`, which holds the thesis tracker's and other skills' flags: never write claim cards there; the
  only write there is the state-change flag in Check step 5), one document per Stocks key (`TSM`, `000660-KS`, `3037-TT`), written with the
  claude-artifacts `db_get` / `db_write` tools (always pass `ifVersion` for an existing document). The page shows it as
  "Thesis watch" on each Stocks page (`#stocks/<KEY>/tw`), with a board of all watched names; page code
  `li/tw-tab.js` (repo `jobs/thesis-watch/page/`). Never republish the page to update data.
- **Inputs:** `meta_thesis/<KEY>` (tenets, conviction, stance, street and numbers blocks, scorecard), the deep dive's
  key variables (`stock_deep/<KEY>` tab `init`), and the data sources below.
- **Universe:** the portfolio = the documents in `meta_thesis`. Other names only when Bobby asks or a deep dive seeds them.
  The Companies DB is not used here.
- **Feedback page:** OpenClaw Agent Feedback `576c595f491082d689e581151461103e`: toggles "Global Feedback to be read
  by every agent" and "Thesis Tracker Feedback" (there is no Thesis Watch toggle; the thesis tracker is the closest
  owner, since this skill writes flags to its `thesis_watch` collection). See Step 0.
- **Routine:** Scheduled task "Thesis watch check" (weekdays 7:47 ET); output shows on Bobby Tech Daily › Stocks ›
  `<KEY>` › Thesis watch and the all-names board (`tw_claims`), plus the Slack DM on a change. No Anthropic Output
  run page and nothing filed to thesis pages: state changes reach the thesis owner only through the `thesis_watch`
  flag (Check step 5).
- **Sources:** see "Sources" below. **Datapoint Filter / Supabase:** do not apply (readings, not datapoint rows).
- **Slack:** Bobby's user id in `tw_claims/_config`.
- **Scratch:** `<scratchpad>/thesis-watch/<date>/` (raw pulls, `feedback.txt`).

## Tools (load in one ToolSearch call, then call by exact name)

`select:mcp__claude-artifacts__db_list,mcp__claude-artifacts__db_get,mcp__claude-artifacts__db_write,mcp__Slack__slack_send_message,mcp__Slack__slack_search_users,mcp__SRS_MCP__s3,mcp__SRS_MCP__snowflake,mcp__SRS_MCP__va_company_data,mcp__FactSet__FactSet_EstimatesConsensus,mcp__Notion__notion-fetch`

Do not explore for other tools. Alt-data tools named in the meta-altdata catalog are loaded, by exact name, only when
a due claim uses that source.

## Precedence

Bobby in this conversation > this file's **Named overrides** (dated, below) > dated feedback rules newer than this
file (retrieval, layout, formatting) > the rest of this file. Thresholds are Bobby's call and the `tw_claims` /
`thesis_watch` write rules (Where things live; Check step 5) stand unless Bobby changes them here. Rules in "Thesis
Tracker Feedback" about filing to thesis pages or moving conviction govern the tracker, not this skill.

**Named overrides:** None yet.

## Step 0 — Feedback page (once per run, first)

Fetch the feedback page once with `mcp__Notion__notion-fetch`. The result is ~400k characters and is saved to a
file: copy it to `feedback.txt` and grep the toggles, never read it whole. Read "Global Feedback to be read by every
agent" (all sub-toggles: Investment Philosophy, Investment Criteria, What is a good long / short, Formatting,
Readability, Key Files to note, Sourcing) and "Thesis Tracker Feedback", and say in the report that no Thesis Watch
toggle exists. Any rule dated after this SKILL.md's version applies per Precedence. If the page cannot be fetched,
continue and say so in the report's Inputs.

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

## Check (mode `check`, default; scheduled weekdays 07:47 ET)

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
   - A flag for the thesis owner: write `thesis_watch/<KEY>_tw_<claim id>_<YYYYMMDD>` (kill criteria: `<KEY>_tw_kill<n>_<YYYYMMDD>`)
     in that collection's existing flag shape: `{ticker, company, date, direction, strength, grade: "tenet", tenet,
     headline, why, action: "Thesis watch", page_url, source, status: "open", created, origin: "thesis-watch"}`.
     `direction` is `weakens` for a move toward red or a tripped kill criterion, `strengthens` for a move toward green;
     `strength` is 2 for a kill criterion or a move to negative, else 1; `date` is the reading's date; `created` is ET
     ISO time (`2026-12-14T07:52-05:00`); `page_url` is `https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc#stocks/<KEY>/tw`. meta-manager sweeps open `thesis_watch` flags and
     routes them to meta-thesis-owner as `thesis_review` tasks; never insert `meta_tasks` rows directly and never write
     `conviction`.
6. Chat reply (or the scheduled run's report): names checked, state changes with dots, kill criteria tripped, sources
   that failed. No message to Bobby when nothing changed. Lay it out as **🎯 Callouts** in three labelled groups,
   honest-fill ("None this run"): **Most positive** (state changes toward green), **Most negative** (state changes
   toward red and tripped kill criteria), **Inflections** (readings that reversed direction vs `prev` without a
   state change); then **📥 Inputs** (claims checked and skipped as not due, sources pulled and those that failed,
   feedback toggles read, rule conflicts); then the cost line last.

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
