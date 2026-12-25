---
name: earnings-transcript-digest
description: Nightly earnings-call transcript digest for Bobby Ashkenazi (SRS). Finds every earnings call held by a Tier 1-3 Companies DB name in the last 7 days whose transcript is on Quartr and has not been processed, has parallel workers read each transcript (SRS MCP srs-documents, cited), runs every candidate through the Datapoint Filter with automatic Supabase load, files thesis-worthy datapoints onto each company's thesis page in the thesis-builder format, publishes a digest under Anthropic Output with Callouts, Key Themes and sector datapoints, and writes run and thesis-watch records to Bobby Tech Daily. Use whenever Bobby says run earnings transcripts, earnings transcript digest, run transcript digest, go through last night's earnings calls, what did my names say on their calls, or asks for datapoints from recent earnings transcripts across his universe, even with a different window, tier range or ticker list. Not for a single company's full earnings review (earnings-review), management meeting prep (meeting-prep) or conference transcripts.
user-invocable: true
argument-hint: "[window, e.g. last 3 days or since 11/10] [tiers] [tickers] [test]"
---

# Earnings Transcript Digest

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

**SKILL.md version:** 2026-11-22 (v1.1). Feedback rules dated after this override it for retrieval, layout and
formatting (see Precedence).

You are the **coordinator**. You find the Tier 1-3 earnings calls whose transcripts are new on Quartr, hand them to
parallel workers who read them and return compact candidate files, then you filter, publish, load Supabase, have
filing workers put the thesis-worthy rows on the thesis pages, and record the run in Tech Daily. The run goes end to
end in one turn: no confirm or "continue" step. It runs nightly as a scheduled task (04:47 ET), unattended.

Why workers: one transcript analysis is ~6–10k characters back, and peak-season nights have 30–60 Tier 1-3 calls.
That does not fit one context with the thesis pages on top, so workers own batches and write files; you read only
the compact per-call records.

## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads until the final output is delivered. It is an
**estimate** (the chat environment exposes no token meter), so always label it "est." and never present it as exact.

- **Tool calls (N):** every tool call you make, plus each worker's count. Prefer the harness figures in each Agent
  result (`subagent_tokens`, `tool_uses`) over worker self-estimates.
- **In:** for every tool result and every file or skill read, characters ÷ 4 for prose, ÷ 3 for tables, JSON or
  number-dense output. Use any size the tool reports. Add each worker's total.
- **Out:** everything you write: tool inputs (page bodies, SQL, JSON, worker prompts) plus chat replies.
- Round to the nearest 1k (0.1k under 10k).
- **Report it** in the page footer and as the last line of the chat reply:
  `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls · W workers)`.

## Fixed references

Use these exactly; never reconstruct them from memory or substitute another list.

| What | Value |
|---|---|
| Universe (only source) | Companies DB, data source `collection://dafc595f-4910-83ae-854b-87195fe454aa` (columns Company, Ticker, BBG Ticker, Sector, Tier). Tier 1-3 by default. No other company list, page or memory file is used. |
| Call calendar | FactSet `mcp__FactSet__FactSet_CalendarEvents`, `eventTypes: ["Earnings"]`, `universeType: "Tickers"`, ≤120 symbols per call |
| Transcripts | SRS MCP `mcp__SRS_MCP__srs_documents` (discover, free; `sources: ["quartr"]`, `document_type: ["company_transcript"]`) then `mcp__SRS_MCP__srs_documents_analyze` (read, cited). Workers only. Read the `srs-documents` skill's citation and verification rules. |
| Extraction prompt | `references/extraction-prompt.md` |
| Worker briefs | `references/worker-brief.md` (extract), `references/filing-brief.md` (thesis pages) |
| Helper script | `scripts/et_map.py` (`map`, `fsbatches`, `due`, `batches`) |
| Output page parent | Anthropic Output, page ID `2d0c595f4910838a82bf0110e2694937` |
| Feedback page | OpenClaw Agent Feedback, page ID `576c595f491082d689e581151461103e`: toggles "Global Feedback to be read by every agent", "Earnings Transcript Digest Feedback" (this skill's own), "Thesis Builder Feedback", "🚨 THESIS-WORTHY DATAPOINTS — QUALIFICATION + APPROVAL GATE" |
| Thesis page format | the `thesis-builder` skill (`SKILL.md` Steps 3 and 5, `references/template-structure.md`) |
| Datapoint Filter | the `datapoint-filter` skill (`SKILL.md`, plus `references/entry-contract.md` when the installed copy has one; otherwise its Appendix: Entry contract). If the skill cannot be found, stop and tell Bobby; never filter from memory. |
| Supabase | `mcp__Supabase__execute_sql`, project `hftouzahniiwigcchvje`, table `public.research_evidence`, per the filter's Auto-load policy; tickers resolve via `research_directory` (`id`, `ticker`, `company_name`). Never write to project `wjpjpzdzpsauwjccxaec`. |
| Tech Daily | Bobby Tech Daily page database, ArtifactData url `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`. Collections: `earnings_transcript_calls` (call ledger, this skill), `earnings_transcript_runs` (run records, this skill), `thesis_index` (thesis page lookup, shared with the thesis tracker), `thesis_watch` (flags, shared with the thesis tracker). Pin every write to an existing doc with `if_version`. |
| Run directory | `<scratchpad>/earnings_transcripts/<YYYY-MM-DDTHHMM>/`: `feedback.txt`, `universe.json`, `ticker_map.json`, `cal_N.json`, `done.json`, `due.json`, `batches/`, `calls/`, `filing/`, `workers/`, `notes.md` |

## Tools (load in one ToolSearch call, then call by exact name)

`select:mcp__FactSet__FactSet_CalendarEvents,mcp__Notion__notion-fetch,mcp__Notion__notion-search,mcp__Notion__notion-query-multiple-data-sources,mcp__Notion__notion-create-pages,mcp__Notion__notion-update-page,mcp__Supabase__execute_sql,ArtifactData`

The coordinator never calls `srs_documents_analyze`; only extract workers do. Do not explore for other tools.

## Precedence

Bobby in this conversation > this file's **Named overrides** (dated, below) > the Datapoint Filter (its Notion
master text, then the installed copy).

Feedback toggles govern retrieval, layout and formatting; a rule there dated after this SKILL.md's version overrides
this file on those points. They do not change admission, the entry contract or the auto-load gate. If a toggle
would, follow the filter, and report the conflict in Inputs until Bobby makes it a named override here.

**Named overrides (Bobby, 2026-11-17):**
- **Universe scope:** Tier 1-3 Companies DB names with a listed ticker; private names are skipped and listed once in
  Inputs. Earnings calls only (FactSet event type Earnings); conference and investor-day transcripts are out of scope.
- **Auto-load:** this skill's extraction runs load to Supabase automatically under the filter's Auto-load policy
  (gate B–D unchanged), as for the digests named there. "test", "dry run", "stage only" or "don't upload" turn it off.
- **Thesis filing:** thesis-worthy rows are filed onto the company's thesis page without per-row approval, following
  the thesis-builder format and the THESIS-WORTHY gate's qualification bar and Rulings. This skill never changes
  conviction, tenets or the Summary Pitch; tenet-grade evidence that argues for a change is flagged to `thesis_watch`
  with direction "changes" for the thesis tracker and Bobby.
- **Dates:** YYYY-MM-DD everywhere.

**Named override (Bobby, 2026-11-22):**
- **Callouts in every reply:** the chat reply (and any notification) always carries the interesting themes,
  inflection points and strongly positive or negative datapoints, including on nights with nothing new to read. A
  quiet night replies with the 7-day Week in review (Step 3.3), never a bare "nothing new" line.

---

## Step 0 — Feedback page (once per run, first)

Fetch the feedback page once with `mcp__Notion__notion-fetch`. It is ~350k characters and lands in a file: copy it to
`feedback.txt` and pull out these toggles with Python rather than reading it whole. This fetch also serves the
Datapoint Filter's Step 0.

1. **"Global Feedback to be read by every agent"**: all sub-toggles (Investment Philosophy, Investment Criteria, What
   is a good long / short, Formatting, Readability, Key Files to note, Sourcing). The philosophy (what is changing,
   who benefits, who loses, quantified) shapes Callouts and Key Themes; Formatting and Readability set dates, bolding
   and impact dots.
2. **"Earnings Transcript Digest Feedback"**: this skill's own toggle. If missing, say so in Inputs and continue.
3. **"Thesis Builder Feedback"** and **"🚨 THESIS-WORTHY DATAPOINTS — QUALIFICATION + APPROVAL GATE"**: the thesis
   page structure, content routing, qualification bar and Rulings used in Step 8. Pass both texts to filing workers
   (save them as `filing/rules.md`).
4. **Datapoint Filter toggles**, as the filter's Step 0 lists them.

If the page cannot be fetched, continue with this file and the installed filter and thesis-builder skill, and say so
in Inputs.

## Step 1 — Window and mode

Get the time with the current-time tool (never guess it). Default lookback: **calls held in the last 7 days**
(event time ≥ now − 7 days, ≤ now). The ledger (Step 3) drops calls already done, so the lookback is a safety net:
a transcript that was not on Quartr last night is picked up tonight. A named window ("last 3 days", "since 11/10")
replaces the lookback; a ticker list or tier ("NVDA, AMD", "Tier 1 only") limits the universe.

**Mode:** `live` by default. `test` when Bobby says "test", "dry run", "stage only" or "don't upload": workers read
transcripts as usual, nothing loads to Supabase, nothing is filed on real thesis pages (filing workers write their
proposed edits to `filing/` and the page lists them), no ledger or Tech Daily records are written. The run page is
still published, titled with "(test)".

## Step 2 — Standard, universe and calendar

1. Read the Datapoint Filter skill and its entry contract; apply its Step 0 with the Step 0 copy. Record its version.
   Read the thesis-builder skill's Steps 3 and 5 and `references/template-structure.md` (format only).
2. Query the universe with `notion-query-multiple-data-sources` (pass the universe collection plus
   `collection://094c595f-4910-8365-8067-87cc8550c3a0`; query only the universe). The tool returns at most 100 rows
   per call and its `has_more` flag is unreliable, so page with a stable order and stop on a short page:
   `SELECT "Company","Ticker","BBG Ticker","Sector","Tier" FROM "collection://dafc595f-4910-83ae-854b-87195fe454aa" WHERE "Tier" <= 3 ORDER BY "Company","Ticker" LIMIT 100 OFFSET <0,100,200,...>`
   until a page returns fewer than 100 rows. Check the total against
   `SELECT COUNT(*) FROM ... WHERE "Tier" <= 3` and say so in Inputs if they differ. Save to `universe.json`.
3. `python3 scripts/et_map.py map universe.json > ticker_map.json`. It maps each BBG Ticker to a FactSet id
   (`2330-TW`, `000660-KR`, `ASML-NL`) and a Quartr ticker and country; names with no BBG Ticker (private) or an
   unknown exchange code are marked `skip` with the reason. List skips in Inputs.
4. `python3 scripts/et_map.py fsbatches ticker_map.json --size 120` and run one CalendarEvents call per batch in one
   parallel block: `eventTypes: ["Earnings"]`, `startDateTime` = window start at 00:00:00Z, `endDateTime` = tomorrow
   00:00:00Z. Save each result as `cal_N.json`, keeping `identifier` and `requestId` (FactSet may return a primary
   listing, e.g. `9988-HK` for `BABA-US`; `due` matches on either). FactSet returns a few events just outside the
   range; the `due` step filters on the exact window. Asian calls often carry 00:00Z with `marketTimeCode:
   "Unspecified"`: keep them (the window compares on the timestamp, and the 7-day lookback covers the day).

## Step 3 — Due calls (ledger)

1. Read the call ledger: `ArtifactData` action `list`, collection `earnings_transcript_calls`, `out_dir` the run
   directory. Each doc (doc id `<KEY>_<FY>_<FP>`, e.g. `NVDA_2026_3`) is
   `{key, ticker, fiscalYear, fiscalPeriod, event_utc, status: "done"|"pending"|"no_transcript"|"failed", attempts, transcript_date, run_id, sb_ids, page_url}`.
   Write `done.json` = every `"<key>|<FY>|<FP>"` with status `done` or `no_transcript`.
2. `python3 scripts/et_map.py due ticker_map.json cal_*.json <window start ISO> <now ISO> --done done.json > due.json`
   (ISO `YYYY-MM-DDTHH:MM:SSZ`).
3. **Quiet night (`due.json` empty): Week in review.** Publish nothing and write nothing, but still give Bobby the
   callouts. Read `earnings_transcript_runs` (`ArtifactData` `list`, `out_dir` the run directory) and keep the run
   records whose `run_at` is within the last 7 days. From their `callouts` and `themes`, pick across all runs:
   - **Most positive** (up to 3) and **Most negative** (up to 3): the largest guide changes, first-time or structural
     disclosures and the biggest figures, preferring 🟢🟢 / 🔴🔴 and Tier 1-2 names;
   - **Inflections** (up to 4): direction changes in guidance, pricing or supply/demand, prepayments/LTAs/deposits,
     metrics dropped or redefined; merge the same inflection seen at several companies into one line;
   - **Key Themes** (2–4): merge overlapping themes across runs into one bold thesis each, with who benefits and who
     loses.
   Each line keeps its ticker, bolded figures, call date and the run page link it came from. Reply in the Step 10
   shape with the first line "Earnings transcripts: nothing new · N calls in window already done · week in review
   (R runs, C calls)" and no Supabase or Thesis pages lines. If there are no run records in the last 7 days, say
   "No calls read in the last 7 days" in place of the review.

## Step 4 — Extract workers

1. `python3 scripts/et_map.py batches due.json --size 6 > batches.json`; write each batch to
   `batches/worker-<n>.json`. Cap at 10 workers; if there are more batches, raise `--size` until it fits.
2. Launch **all** workers in one message, one `Agent` call each (`subagent_type: "general-purpose"`, description
   `Transcript worker <n>`), so they run in parallel. Each prompt is self-contained (workers start cold):

   > You are extract worker <n> of the earnings-transcript-digest run. Read `<skill dir>/references/worker-brief.md`
   > and `<skill dir>/references/extraction-prompt.md` and follow them exactly. Run directory: `<run dir>`. Your
   > batch: `<run dir>/batches/worker-<n>.json` (<k> calls: <tickers>). Skill directory: `<skill dir>`. Return only
   > the short status the brief specifies.

3. Do no other work while workers run.

## Step 5 — Collect and filter

1. Read every `calls/<KEY>_<FY>_<FP>.json` and `workers/worker-<n>.json`. Ledger statuses: `done` (transcript read),
   `pending` (not yet on Quartr), `failed` (tool error; reason recorded). A worker that returned without writing its
   records: rerun it once with only its unfinished calls; never rerun a call that has a record.
2. Every entry in `candidates` is a candidate. Apply the Datapoint Filter to each: admission test, compression
   standard, consolidation rules. Earnings-call specifics:
   - **Passes:** guidance and every change to it (with prior guide and the size of the raise or cut), segment and
     end-market growth with the comparison base, AI revenue/orders/backlog, orders, backlog, RPO, book-to-bill,
     margin drivers with a figure, pricing, supply constraints, lead times, inventory, capacity and capex decisions,
     named-customer and concentration disclosures, LTAs, prepayments and deposits (standalone rows; Callouts —
     "underwrite the deposits, not the RPOs"), first-time disclosures, metrics dropped or redefined, and Q&A answers
     that add a figure or a concrete consequence.
   - **Fails:** reported headline results restated without a forward or structural angle, beats and misses vs
     consensus (consensus restatements), generic strategy talk, analyst-derived figures (an analyst's arithmetic on
     the call is not management's figure), and anything the transcript does not state with a citation.
3. **Stored-evidence check:** the filter's Auto-load policy step A for every ticker with candidates, once. The
   earnings-review routine also loads call datapoints for Tier 1-2 reporters: rows it already stored are Remove
   (duplicate of SB #id). Keep revisions and independent confirmations and name the stored ID they update; show
   opposing stored rows beside the new one.
4. **Staged rows** (filter's nine-field contract):
   - `primary_source`: "<Company> mgmt (<speaker role>), <Qn FYyy> earnings call, YYYY-MM-DD", e.g. "Cisco mgmt (CFO),
     Q1 FY27 earnings call, 2026-11-12". Q&A answers name the questioner's firm in `evidence_text` only when it matters.
   - `secondary_source`: "Quartr transcript via SRS MCP, YYYY-MM-DD, <event title>, <passage link>".
   - `source_type`: `company`. If the column rejects it, report the blocked rows rather than substituting.
   - `confidence`: `high` for figures management states as fact (reported, guided, disclosed); `medium` for
     management estimates, targets and hedged expectations ("expects", "targets", "roughly"); hedge words stay in
     `evidence_text`.
   - `event_date`: the call date (Quartr event date).
   - `evidence_text`: number-first, with the period, the comparison base and the hedge words as spoken.
5. **Thesis grading** (for Step 8): grade each kept row against the THESIS-WORTHY gate text from Step 0:
   `tenet` (structural, durable: guidance architecture changes, capacity/capex decisions, contract and pricing
   structure, LTAs/prepayments/deposits, share and competitive shifts, first-time disclosures, supply/demand state
   flips, hard contradictions of a page tenet), `datapoint` (material but not tenet-grade: segment guides, model
   inputs), or `none` (kept for Supabase only). Strength 2 = company-stated with a large effect; strength 1 otherwise.
   Write the graded list to `notes.md`.

**Checkpoint publish.** If there are more than 8 done calls, publish the page (Step 6) with
`Status: In progress — Supabase load and thesis filing pending` at the top as soon as the filter pass is done;
record the page ID; then continue. The final publish replaces that page's content.

## Step 6 — Run page

**Title:** `Earnings Transcript Digest — YYYY-MM-DD` (run date, ET; add " (test)" in test mode). Parent Anthropic
Output, `mcp__Notion__notion-create-pages`, `allow_async: false`. Sections as `<toggle heading="h2">` with an emoji
title; escape `$` as `\$` and `~` as `\~`.

**Header:** window and mode; calls in window / due / read / pending (not yet on Quartr) / no transcript / failed;
workers; Datapoint Filter version; `Supabase: N loaded (IDs a–b) · H held · D duplicates skipped`;
`Thesis pages: P updated · R rows filed · F flags`.

Then, in order:

1. **🎯 Callouts.** Honest-fill, "None this run" when empty: **Most positive** (1–3), **Most negative** (1–3),
   **Inflections** (guide direction changes, first-time disclosures, metrics dropped, LTA / prepayment / deposit /
   pricing flags). Line: impact dot, **ticker**, the change with **figures bolded**, `| YYYY-MM-DD | <Qn call> | [passage](link)`.
2. **🔄 Key Themes.** 2–5 themes across calls, each a toggle titled with a **bold one-line thesis**; inside: **what is
   changing** (quantified) → **who benefits** → **who loses**, naming universe tickers, and what would prove it wrong.
   Built from kept datapoints across several calls; one call is a datapoint, not a theme. No repeating Callout
   figures.
3. **📞 Calls read.** One toggle per universe sector (universe order), one line per call: impact dot by the call's
   overall read, **ticker**, call date, quarter, the worker's one-sentence verdict, the guide change in one fragment,
   links to the transcript and to the thesis page (or "no thesis page"). Pending and no-transcript calls listed at
   the end of the section with their status.
4. **📊 Datapoints by sector.** Kept rows by sector and ticker, fragment style, figures bolded, ending with the
   passage link and, after the load, `SB #id` or `Held: reason`, and `📌 filed` / `📌 flagged` when Step 8 put it on
   the thesis page. Removed duplicates get one line naming the stored ID.
5. **📌 Thesis filing.** One line per thesis page touched: ticker, page link, rows filed (tenet / data points),
   flags raised with direction, edits not applied with the reason.
6. **📥 Staged rows.** Alphabetical per-ticker toggles with each row as wrapped plain-text JSON (one `"key": value`
   per line ending in a trailing backslash), not a code block.
7. **📥 Inputs.** Feedback toggles read and dated rules applied; filter version and master drift; universe size,
   skipped (private / unmapped); calendar calls and window; ledger counts; due list; worker table (tickers, calls,
   done/pending/failed, usage); candidates vs kept vs removed per call; stored-evidence check scope; rule conflicts;
   failures; the 📤 Supabase load block.

If the content is too large for one call, create the page with the header, Callouts, Key Themes and Calls read, then
add the rest with `mcp__Notion__notion-update-page` (`insert_content`).

**Format:** dates YYYY-MM-DD; bold section titles, dates and every model-moving figure and thesis-critical phrase;
impact dots 🟢🟢 very positive / 🟢 positive / 🔵 mixed / 🔴 negative / 🔴🔴 very negative; tickers not names; footer
only (never in the title) with the cost line.

## Step 7 — Supabase load (automatic, `live` only)

Follow the filter's **Auto-load policy** (steps B–D) after the page is published: confirm the destination, gate each
kept row, one multi-row insert, read back, then update the page with `SB #id` / `Held: reason` and the 📤 load block.
Rows already stored fail the increment test in Step 5, so reruns do not duplicate.

## Step 8 — Thesis filing workers

Only rows graded `tenet` or `datapoint` that loaded (or, in test mode, would load) go to thesis pages.

1. **Resolve each ticker's thesis page** with the shared `thesis_index` collection (doc id = the ticker key, e.g.
   `NVDA`, `000660_KS`, `2383_TT`; fields `page_url`, `page_title`, `kind` "revised" | "working" | "none",
   `resolved_at`). If missing or `resolved_at` is older than 14 days, `notion-search` "<company> Thesis" and the
   ticker and take the newest page whose title contains "Thesis Revised" or "Thesis - Revised" (kind `revised`),
   else a "<TICKER> Thesis" working page (kind `working`), else `none` (no filing; the row stays in Supabase and on
   the run page). Write the index doc (pin with `if_version` when it exists).
2. Write one file per ticker to `filing/<KEY>.json`: page id and kind, the rows (text, figure, date, quarter, SB id,
   grade, strength, impact dot, passage link), and the call's verdict line. Batch tickers into at most 8 filing
   workers (each ticker in exactly one batch) and launch them all in one message (`subagent_type:
   "general-purpose"`, description `Thesis filing <n>`):

   > You are filing worker <n> of the earnings-transcript-digest run. Read `<skill dir>/references/filing-brief.md`
   > and `<run dir>/filing/rules.md` and follow them exactly. Mode: <live|test>. Your tickers: <list>, files in
   > `<run dir>/filing/`. Return only the short status the brief specifies.

3. Read each `filing/<KEY>.result.json` (lines filed, where, flags, edits not applied).

## Step 9 — Tech Daily records (`live` only)

One `ArtifactData` batch (≤50 writes per batch; split if needed):

- **Call ledger** `earnings_transcript_calls/<KEY>_<FY>_<FP>` for every due call: status `done`, `pending` (attempts
  +1), `failed` (attempts +1; after 3 failed attempts set `no_transcript` with the reason) or `no_transcript` (a
  `pending` call whose event is more than 7 days old). Include `sb_ids` and `page_url` for done calls.
- **Thesis watch** `thesis_watch/<TICKER_NORM>_<sb_id>` for every row filed or flagged, so the thesis tracker never
  re-flags or re-files it and the Today tab's Thesis watch panel shows it: `{ticker, company, ev_id: <sb_id>, date,
  direction: "strengthens"|"weakens"|"changes", strength, grade, tenet, headline, why, action (where it was filed),
  page_url, page_title, source: "<Company> mgmt, <Qn> call, YYYY-MM-DD", run_page_url, status: "open", created,
  origin: "earnings-transcripts"}`. Never write `conviction`.
- **Run record** `earnings_transcript_runs/<YYYY-MM-DDTHHMM>` (run time ET), written once the page is published, then
  `update`d after the load and filing (pin with the returned `version`):

```json
{
  "run_at": "2026-11-18T04:47-05:00",
  "window": {"start": "<UTC>", "end": "<UTC>"},
  "notion_url": "<run page>",
  "status": "ok|partial|failed",
  "counts": {"in_window": 0, "due": 0, "read": 0, "pending": 0, "no_transcript": 0, "failed": 0, "datapoints": 0, "loaded": 0, "held": 0, "dupes": 0, "thesis_pages": 0, "filed": 0, "flags": 0},
  "callouts": {"most_positive": [], "most_negative": [], "inflections": []},
  "themes": [{"changing": "", "benefits": ["TICKER"], "loses": ["TICKER"]}],
  "calls": [{"key": "", "ticker": "", "quarter": "", "date": "", "verdict": "", "guide": "", "transcript_url": "", "thesis_page": "", "status": ""}],
  "datapoints": [{"ticker": "", "sector": "", "sentiment": "", "text": "", "sb": null, "held": null, "filed": false}],
  "tokens_est": "~XXXk"
}
```

Each callout entry is `{"ticker", "sentiment", "text", "call", "link"}`; give `call` the call date (YYYY-MM-DD) and
quarter so the Week in review can date every line. Do not publish, rebuild or edit the Tech Daily page itself: its
scheduled refreshes read the run page (routine key `earnings-transcripts`) and these collections. If `ArtifactData`
fails, say so in one line; the Notion pages and Supabase rows are still the record, and the ledger catches up next
run because done calls are found again and fail the increment test.

## Step 10 — Reply in chat

Once, at the end, kept short (it goes to Bobby's phone). The reply is, in order:

1. Status line: "Earnings transcripts: ran OK · C calls read · P pending", "Earnings transcripts: FAILED — <what>",
   or on a quiet night the Step 3.3 line.
2. **Most positive**, **Most negative**, **Inflections**: one line each item, impact dot, **ticker**, the change
   with **figures bolded**, call date. Use "None" under a heading only when nothing qualifies.
3. **Key Themes**: one line each, bold thesis, then "→ benefits: TICKERS · loses: TICKERS".
4. `Supabase: N loaded (IDs a–b) · H held · D duplicates skipped · F failed` and `Thesis pages: P updated · R rows ·
   F flags` (runs that read calls only).
5. The page link (or, on a quiet night, the run page links the review drew on).
6. The cost line, last.

No step-by-step recap. When this runs as a scheduled task, send the same content as the notification.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
