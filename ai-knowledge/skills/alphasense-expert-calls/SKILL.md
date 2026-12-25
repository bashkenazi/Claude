---
name: alphasense-expert-calls
description: AlphaSense expert-call (Tegus) diligence run for Bobby Ashkenazi (SRS). Finds every AlphaSense expert call published in the last 24 hours on a Tier 1-3 Companies DB name, has parallel workers write a summary-first diligence write-up for each call (verdict and 5-6 bullets on the stock's key variables, then the detail) and file it to the ticker's thesis page under Expert Calls, runs the calls' datapoints through the Datapoint Filter, publishes a digest under Anthropic Output in Notion with Callouts, Key Themes and sector datapoints, auto-loads qualifying rows to Supabase and writes a run record to Bobby Tech Daily. Use whenever Bobby says run expert calls, run AlphaSense expert calls, expert call digest, diligence summaries, run the diligence summarizer, summarize today's expert calls, or asks what experts said on AlphaSense about his names, even with a different window or tier range. Not for broker research (alphasense-digest), BWG (bwg-digest), or a one-off question about one company (alphasense).
user-invocable: true
argument-hint: "[window, e.g. last 3 days or 11/10] [tiers] [test]"
---

# AlphaSense Expert Calls

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


**SKILL.md version:** 2026-11-11 (v1.0). Feedback rules dated after this override it for retrieval, layout and
formatting (see Precedence).

You are the **coordinator**. You find the day's AlphaSense expert calls on Bobby's Tier 1-3 names, hand them to
parallel workers who write and file one full Diligence Summary per call, then filter the calls' datapoints, publish
the run page, load Supabase and record the run. The run goes end to end in one turn: no confirm or "continue" step.

Why parallel workers: a full summary is one paid GenSearch per call (~1 minute and ~35k characters each), and a
normal day has 60–100 matching calls. That cannot fit in one context, so each worker owns a batch of tickers and
writes its summaries to files and thesis pages; you only read the compact per-call records.

## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads until the final output is delivered. It is an
**estimate** (the chat environment exposes no token meter), so always label it "est." and never present it as exact.

- **Tool calls (N):** every tool call you make, plus each worker's count (Step 6). Prefer the harness figures in
  each Agent result (`subagent_tokens`, `tool_uses`): worker self-estimates ran about half the real figure in testing.
- **In:** for every tool result and every file or skill read, add its approximate size in tokens: characters ÷ 4 for
  prose, characters ÷ 3 for tables, JSON or number-dense output. Use any size the tool reports. Add each worker's
  reported in/out; if an Agent result reports total tokens, use that for that worker instead.
- **Out:** the approximate size of everything you write: tool inputs (page bodies, SQL, JSON, worker prompts) plus
  chat replies.
- Round to the nearest 1k (0.1k under 10k).
- **Report it** in the page footer and as the last line of the chat reply:
  `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls · W workers)`.
- **Sub-step runs:** if run inside another skill, print no separate line; the parent's tally includes this work.

## Fixed references

Use these exactly; never reconstruct them from memory or substitute another list.

| What | Value |
|---|---|
| Expert calls | AlphaSense via SRS MCP: `mcp__SRS_MCP__alphasense_doc_search` (find, free), `mcp__SRS_MCP__alphasense_genai` (read, paid; workers only), `mcp__SRS_MCP__alphasense_check` (status, free). Read the `alphasense` skill before the first search. |
| Universe (only source) | Companies DB, view https://app.notion.com/p/ca84b2db389a4ce388c8644c3002d65e?v=2bcc8b74ef8f4aa59c115e760d311038, data source `collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87` (columns Company, Ticker, Sector, Tier). Tier 1-3 by default. |
| Alias table | `references/universe-aliases.csv`: each universe ticker's search term and AlphaSense company name(s). Matching is exact on these names. |
| Diligence template | `references/diligence-prompt.md`: the expert-call version of Bobby's Diligence Summarizer '26 (the Notion master stays unchanged for its other uses) |
| Worker brief | `references/worker-brief.md` |
| Helper script | `scripts/as_calls.py` (`batches`, `match`, `plan`) |
| Output page parent | Anthropic Output, page ID `33ba883333de80a6ab40d2ed18985f31` |
| Thesis pages | `[TICKER or name] Thesis - Revised`, else `[...] Thesis`; summaries go under a top-level **Expert Calls** section |
| Feedback page | OpenClaw Agent Feedback, page ID `33aa883333de817c853ef25feefea41d`: toggles "Global Feedback to be read by every agent" and "AlphaSense Expert Calls Feedback" |
| Datapoint Filter | the `datapoint-filter` skill (`SKILL.md`, plus `references/entry-contract.md` when the installed copy has one; otherwise its Appendix: Entry contract). If the skill cannot be found, stop and tell Bobby; never filter from memory. |
| Supabase | `mcp__Supabase__execute_sql`, project and table per the filter's Auto-load policy; tickers resolve via `research_directory` (`id`, `ticker`, `company_name`) |
| Tech Daily | Bobby Tech Daily artifact `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`, database collection `as_expert_runs` |
| Run directory | `<scratchpad>/as_expert/<YYYY-MM-DDTHHMM>/`: `feedback.txt`, `universe.json`, `s1.json`…, `calls.json`, `plan.json`, `batches/`, `summaries/`, `calls/`, `context/`, `workers/`, `notes.md` |

**What each filed call looks like** (built by the workers, per `references/worker-brief.md`): a header line with
date, ticker, expert and characterization; a stand-alone **Summary** (verdict on the strongest first-hand figure,
expert weight, 🔺 inflection flag, then 5–6 bullets under the 3–4 variables from the thesis page's What Matters
section, each with the figure bolded, the comparison with the last check or stored evidence, and the tenet it moves);
then Expert and visibility, Key numbers, What changed vs last check, Supply-chain flags, Share shifts, Bull / Bear,
Thesis impact, Questions to follow up, Sentiment, and the Q&A in a collapsed toggle. Bobby reads the Summary and
skims the bold; everything below supports it.

## Tools (load in one ToolSearch call, then call by exact name)

`select:mcp__SRS_MCP__alphasense_doc_search,mcp__SRS_MCP__alphasense_check,mcp__Notion__notion-fetch,mcp__Notion__notion-query-multiple-data-sources,mcp__Notion__notion-create-pages,mcp__Notion__notion-update-page,mcp__Supabase__execute_sql,ArtifactData`

The coordinator never calls `alphasense_genai`; only workers do. Do not explore for other tools.

## Precedence

Bobby in this conversation > this file's **Named overrides** (dated, below) > the Datapoint Filter (its Notion
master text, then the installed copy).

Feedback toggles govern retrieval, layout and formatting; a rule there dated after this SKILL.md's version overrides
this file on those points. They do not change admission, the entry contract or the auto-load gate. If a toggle
would, follow the filter, and report the conflict in Inputs until Bobby makes it a named override here.

**Named overrides:**
- **Universe scope (2026-11-11):** a call qualifies only when the company AlphaSense tags it to is a Tier 1-3 name
  (exact alias match). Inside a call, datapoints on other companies are kept only with a clear read-through to a
  universe name, and the row goes on that name.
- **Full summary for every qualifying call (2026-11-11):** Bobby chose full Diligence Summaries for all Tier 1-3
  calls via parallel workers, accepting one paid GenSearch per call.
- **Dates (2026-11-11):** YYYY-MM-DD everywhere, including the template's Date section (Global Formatting toggle).

---

## Step 0 — Feedback page (once per run, first)

Fetch the feedback page once with `mcp__Notion__notion-fetch`. It is ~350k characters and lands in a file: copy it to
`feedback.txt` and pull out these toggles with Python rather than reading it whole. This fetch also serves the
Datapoint Filter's Step 0.

1. **"Global Feedback to be read by every agent"**: all sub-toggles (Investment Philosophy, Investment Criteria, What
   is a good long / short, Formatting, Readability, Key Files to note, Sourcing). The philosophy (what is changing,
   who benefits, who loses, quantified) shapes Callouts and Key Themes; Formatting and Readability set dates, bolding
   and impact dots.
2. **"AlphaSense Expert Calls Feedback"**: this skill's own toggle. If missing, say so in Inputs and continue.
3. **"Diligence Summarizer — Reference Material"**: the expert-call prompt deliberately differs from this master
   (summary-first, no descriptive sections). Read it only for rules both share (dates, figures, sentiment scale): if
   Bobby has changed one of those, apply it to the expert-call prompt for this run and report it in Inputs.
4. **Datapoint Filter toggles**, as the filter's Step 0 lists them.

If the page cannot be fetched, continue with this file and the installed filter, and say so in Inputs.

## Step 1 — Window and mode

Default window: `LAST_24_HOURS`, timezone `America/New_York`. A named date ("for 11/10") is that calendar day in ET
(`date_from`/`date_to`); a named window ("last 3 days", "since Friday") replaces the default. Monday runs use "since
Friday 00:00 ET" unless Bobby says otherwise.

**Mode:** `live` by default. `test` when Bobby says "test", "dry run", "stage only" or "don't upload": before
launching workers, create one mock thesis page per worker under Anthropic Output (`TEST Thesis - Revised (worker
<n>)`, with Thesis, Data Points, Data Sources and Old sections as `<toggle heading="h2">`), and workers file there
instead of real thesis pages; nothing loads to Supabase and no Tech Daily record is written. Bobby may also limit a
run to tickers, a tier or a number of calls ("expert calls on NVDA, AVGO", "Tier 1 only", "test on 6 calls").

**Cost, for the record:** each call costs one paid GenSearch and, in the tests of 2026-11-11, ~90–100k worker
tokens (summary, thesis-page and Supabase context, filing). A 90-call day is roughly 8–9M worker tokens. Report the
real total in the footer every run.

## Step 2 — Standard and universe

1. Read the Datapoint Filter skill and its entry contract; apply its Step 0 with the Step 0 copy. Record its version.
2. Query the universe with `notion-query-multiple-data-sources` (pass the universe collection plus
   `collection://350a8833-33de-8078-a0fe-000b4ca83e10`; query only the universe), paging by 100 until `has_more` is
   false: `SELECT "Company","Ticker","Sector","Tier" FROM "collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87" WHERE "Tier" <= 3 LIMIT 100 OFFSET <0,100,200…>`.
   Save to `universe.json`.
3. Any universe ticker missing from the alias table is listed by `as_calls.py match` as `unaliased`: resolve it once
   with `alphasense_check(action="company", ticker=...)` (or `company=` for non-US names), pick the exact public
   company (not ETFs, subsidiaries or SPVs), and list the proposed alias row in Inputs so Bobby can add it to the
   skill. Include it in this run.

## Step 3 — Sweep the window (free)

1. `python3 scripts/as_calls.py batches universe.json references/universe-aliases.csv --size 35` prints ~7 keyword
   strings (quoted company names joined by OR).
2. Run every batch in one parallel block: `alphasense_doc_search(keyword=<batch>, document_types=["expert_calls"],
   date_preset or date_from/date_to, timezone="America/New_York", max_documents=250)`.
3. Save each result as `sN.json`. Large results are saved to a tool-results file: copy that file. A result returned
   inline (small): write a compact JSON with `documents` (id, title, released, url, companies) and the
   `total_count` / `has_more` fields; keeping only documents tagged to a company is fine.
4. If any result shows `has_more: true`, split that batch in two and run both halves; never accept a capped search.

## Step 4 — Match and review

1. `python3 scripts/as_calls.py match universe.json references/universe-aliases.csv s*.json > calls.json`.
   - **Relevant** = the call's tagged company is exactly one of a universe ticker's AlphaSense names (after stripping
     Inc / Corp / Ltd / Holdings and similar). Each expert call carries one tagged company.
   - **Near misses** (same first word, different company, e.g. Credo Ai vs Credo Technology, Siemens AG vs Siemens
     Energy) are never kept automatically. Check each title: keep it only if the call is clearly about the universe
     company, and list every near miss with the decision in Inputs.
2. **Already processed:** read the last 3 `as_expert_runs` records with `ArtifactData` (action `list`, collection
   `as_expert_runs`) and drop calls whose `doc_id` is listed there as done. Workers also skip calls already on a
   thesis page, so a rerun never pays twice for a filed call.
3. Write the relevant list, drops and near-miss decisions to `notes.md`.

If nothing is relevant, publish nothing: say so in chat in one line with the count of calls seen.

## Step 5 — Plan and launch workers

1. `python3 scripts/as_calls.py plan calls.json --per-worker 10 --max-workers 10 [--only T1,T2] > plan.json`.
   Every call for a ticker lands in one batch, so only one worker writes to a thesis page. Write each batch to
   `batches/worker-<n>.json`.
2. Launch **all** workers in one message, one `Agent` call each (`subagent_type: "general-purpose"`, description
   `Expert calls worker <n>`), so they run in parallel. Each prompt is self-contained (workers start cold):

   > You are worker <n> of the alphasense-expert-calls run. Read `<skill dir>/references/worker-brief.md` and follow
   > it exactly. Run directory: `<run dir>`. Your batch: `<run dir>/batches/worker-<n>.json` (<k> calls, tickers
   > <list>). Skill directory: `<skill dir>`. Mode: <live|test>. [test only: Mock thesis page for all your tickers:
   > `<page id>`.] Return only the short status the brief specifies.

3. Do not do other work while workers run; their results arrive as each one finishes.

## Step 6 — Collect

Read every `calls/<doc_id>.json` and `workers/worker-<n>.json`. Build the status ledger: done, filed, not filed
(with reason), pending (with conversation_id), failed. A worker that returned without writing its records: rerun
that worker once with only its unfinished calls (Step 5 prompt, new batch file); never resubmit a call that has a
conversation_id; recover it with `alphasense_check(action="status")` instead.

## Step 7 — Filter the datapoints

Every `new_datapoints` entry is a candidate. Apply the Datapoint Filter to each: admission test (the strict bar for
qualitative expert views applies; a single expert is a small sample, so it passes only with a quantified rate, a
share change, paid usage, a monetization correction or another concrete consequence), compression standard,
consolidation rules (calls repeating the same figure from the same expert type are one event; several independent
experts with consistent numbers on the same company are corroboration and say so).

**Stored-evidence check:** the filter's Auto-load policy step A for all tickers with candidates, once. Mark restated
events Remove (duplicate of SB #id); keep revisions and independent confirmations and name the stored ID they update;
show opposing stored rows beside the new one.

**Staged rows** (filter's nine-field contract):
- `primary_source`: the expert, as the call describes them, plus "AlphaSense expert call" and the interview date if
  given, e.g. "Senior procurement manager at a semiconductor manufacturer (AlphaSense expert call, 2026-11-07)".
  Never invent a name or employer.
- `secondary_source`: "AlphaSense expert call, YYYY-MM-DD, <title>, <url>".
- `source_type`: `independent_research` (expert network; the live enum has no expert-call value). If rejected,
  report the blocked rows rather than substituting.
- `confidence`: `medium` for the expert's own first-hand figures (their orders, purchases, prices paid or quoted,
  lead times quoted, their practice's revenue) when the worker graded the expert High or Medium; `low` for a
  Low-weight expert, estimates, forecasts and hearsay. Low rows are held at load.
- `event_date`: the call's publication date (`released`).
- `evidence_text`: number-first, with the period, the baseline and "(expert first-hand)" or "(expert estimate)".

## Step 8 — Run page

**Title:** `AlphaSense Expert Calls — YYYY-MM-DD` (window end, ET). Parent Anthropic Output,
`mcp__Notion__notion-create-pages`, `allow_async: false`. Sections as `<toggle heading="h2">` with an emoji title;
escape `$` as `\$` and `~` as `\~`.

**Header:** window and mode; calls seen / relevant / summarized / filed / not filed / pending / failed; workers;
Datapoint Filter version; `Supabase: N loaded (IDs a–b) · H held · D duplicates skipped`.

Then, in order:

1. **🎯 Callouts.** Honest-fill, "None this run" when empty: **Most positive** (1–3), **Most negative** (1–3),
   **Inflections** (direction changes vs prior calls or stored evidence; LTA, prepayment, deposit or pricing flags).
   Line: impact dot, **ticker**, the change with **figures bolded**, `| YYYY-MM-DD | expert | [call](url)`.
2. **🔄 Key Themes.** 2–5 themes across calls, each a toggle titled with a **bold one-line thesis**; inside: **what is
   changing** (quantified) → **who benefits** → **who loses**, naming universe tickers, and what would prove it wrong.
   Built from kept datapoints and several calls; one call is a datapoint, not a theme. No repeating Callout figures.
3. **📞 Calls by sector.** One toggle per universe sector (universe order), one line per call: impact dot by the
   call's overall characterization, **ticker**, date, expert (short), the worker's one-sentence verdict, links to
   the AlphaSense call and to the thesis page (or the not-filed reason; in `test` mode, the mock page). Add the
   expert weight and 🔺 when the call is an inflection.
4. **📊 Datapoints by sector.** Kept rows by sector and ticker, fragment style, figures bolded, ending with the
   citation link and, after the load, `SB #id` or `Held: reason`.
5. **📥 Staged rows.** Alphabetical per-ticker toggles with each row as wrapped plain-text JSON (one `"key": value`
   per line ending in a trailing backslash), not a code block.
6. **📥 Inputs.** Feedback toggles read and dated rules applied; Diligence template drift; filter version and
   master drift; window, searches (batch, total, has_more, splits); calls seen and matched; near misses and
   decisions; unaliased tickers and proposed alias rows; already-processed calls skipped; worker table (tickers,
   calls, done/filed/failed, usage); thesis pages created an Expert Calls section on; pending conversation IDs;
   candidates vs kept vs removed per call; stored-evidence check scope; rule conflicts; failures; the 📤 Supabase
   load block.

If the content is too large for one call, create the page with the header, Callouts, Key Themes and Calls by
sector, then add the rest with `mcp__Notion__notion-update-page` (`insert_content`).

**Format:** dates YYYY-MM-DD; bold section titles, dates and every model-moving figure and thesis-critical phrase;
impact dots 🟢🟢 very positive / 🟢 positive / 🔵 mixed / 🔴 negative / 🔴🔴 very negative; tickers not names; footer
only (never in the title) with the cost line.

## Step 9 — Supabase load (automatic, `live` only)

Follow the filter's **Auto-load policy** (steps B–D) after the page is published: confirm the destination, gate
each kept row, one multi-row insert, read back, then update the page with `SB #id` / `Held: reason` and the 📤 load
block. Rows already stored fail the increment test in Step 7, so reruns do not duplicate.

## Step 10 — Tech Daily run record (`live` only)

`ArtifactData` action `set` on the Tech Daily URL, collection `as_expert_runs`, doc id `YYYY-MM-DDTHHMM` (run time
ET), written once the page is published, then `update`d after the load (pin with the returned `version`):

```json
{
  "run_at": "2026-11-11T08:40-05:00",
  "window": {"start": "<UTC>", "end": "<UTC>"},
  "notion_url": "<run page>",
  "counts": {"seen": 408, "relevant": 94, "summarized": 94, "filed": 90, "pending": 0, "failed": 0, "datapoints": 0, "loaded": 0, "held": 0},
  "callouts": {"most_positive": [], "most_negative": [], "inflections": []},
  "themes": [{"changing": "", "benefits": ["TICKER"], "loses": ["TICKER"]}],
  "calls": [{"doc_id": "", "ticker": "", "date": "", "expert": "", "characterization": "", "verdict": "", "url": "", "thesis_page": ""}],
  "datapoints": [{"ticker": "", "sector": "", "sentiment": "", "text": "", "sb": null, "held": null}]
}
```

The `calls` list is also the processed-call log Step 4 reads. Do not republish the Tech Daily page. If
`ArtifactData` fails, say so in one line; the Notion pages and Supabase rows are still the record.

## Step 11 — Reply in chat

Once, at the end, kept short: whether the run completed cleanly (or what failed, pending or not filed), the
Callouts, the page link, the `Supabase: …` line, and the cost line last. No step-by-step recap.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
