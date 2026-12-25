---
name: bwg-digest
description: BWG Strategy expert-network digest for Bobby Ashkenazi (SRS). Sweeps every BWG note published in the last 24 hours (Forum Synopses, Market Insight Surveys, Channel Research, Executive Viewpoints) from the SRS Snowflake BWG view, keeps notes where a Tier 1-3 Companies DB name is the subject or is named, reads them in full, runs every candidate through the Datapoint Filter, publishes a digest under Anthropic Output in Notion with Callouts, Key Themes and sector datapoints, auto-loads qualifying rows to Supabase and writes a run record to Bobby Tech Daily. Use whenever Bobby says run BWG digest, run BWG, BWG digest, digest BWG, what's new from BWG, any BWG on my names, or asks for the latest BWG expert calls or surveys across his coverage, even with a different window or tier range. Not for one company's BWG history (use srs-documents) or AlphaSense Tegus expert calls.
user-invocable: true
argument-hint: "[window, e.g. last 3 days or 11/10] [tiers]"
---

# BWG Digest

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


**SKILL.md version:** 2026-11-10 (v1.1: shared conventions added: feedback-page read, precedence, Key Themes,
Inputs). Feedback rules dated after this override it for retrieval, layout and formatting (see Precedence).

The Tech Specialist digest (tech-email-digest-new) applied to BWG Strategy research. Same feedback read, Datapoint
Filter, sourcing, sector layout, Anthropic Output page, Supabase auto-load and cost footer; the difference is
retrieval. BWG notes live in one Snowflake view, so the run sweeps the window in a single query and matches companies
to the universe, rather than reading a mail folder. It runs end to end in one turn: no confirm or "continue" step.

## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads until the final output is delivered. It is an
**estimate** (the chat environment exposes no token meter), so always label it "est." and never present it as exact.

- **Tool calls (N):** count every tool call: MCP tools, Snowflake/Notion/Supabase/ArtifactData, bash, file and skill reads.
- **In:** for every tool result and every file or skill read, add its approximate size in tokens: characters ÷ 4 for
  prose, characters ÷ 3 for tables, JSON or number-dense output. Use any size the tool reports.
- **Out:** add the approximate size of everything written: tool inputs (page bodies, SQL, JSON) plus chat replies.
- Round to the nearest 1k (0.1k under 10k).
- **Report it** in the page footer and as the last line of the chat reply:
  `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.
- **Sub-step runs:** if run inside another skill, print no separate line; the parent's tally includes this work.

## Fixed references

Use these exactly; never reconstruct them from memory or substitute another list.

| What | Value |
|---|---|
| BWG source | Snowflake view `SRS_MCP.BWG.ENTITY_TIMELINE` via `mcp__SRS_MCP__snowflake` (action `query`). One row per note × tagged company. |
| Universe (only source) | Companies DB, view https://app.notion.com/p/ca84b2db389a4ce388c8644c3002d65e?v=2bcc8b74ef8f4aa59c115e760d311038, data source `collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87` (columns Company, Ticker, Sector, Tier). Tier 1-3 by default. No other company list, page or memory file is used for matching or sector mapping. |
| Output page parent | Anthropic Output, page ID `33ba883333de80a6ab40d2ed18985f31` |
| Feedback page | OpenClaw Agent Feedback, page ID `33aa883333de817c853ef25feefea41d`: toggles "Global Feedback to be read by every agent" and "BWG Digest Feedback" |
| Datapoint Filter | the `datapoint-filter` skill (`datapoint-filter/SKILL.md`, plus `references/entry-contract.md` when the installed copy has one; otherwise its Appendix: Entry contract). It is the admission test, stored-evidence check, compression standard, nine-field entry contract and auto-load gate for every datapoint. If the skill cannot be found, stop and tell Bobby; never filter from memory. |
| Supabase | `mcp__Supabase__execute_sql`, project and table per the filter's Auto-load policy. Tickers resolve via `research_directory` (columns `id`, `ticker`, `company_name`). |
| Tech Daily | Bobby Tech Daily artifact `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`, database collection `bwg_runs` |
| Matcher | `scripts/match_universe.py` in this skill's base directory |
| Scratch | `<scratchpad>/bwg_digest/`: `feedback.txt`, `universe.json`, `bwg_rows.json`, `matches.json`, `notes.md`, `state.md` |

## Tools (load in one ToolSearch call, then call by exact name)

`select:mcp__SRS_MCP__snowflake,mcp__Notion__notion-fetch,mcp__Notion__notion-query-multiple-data-sources,mcp__Notion__notion-create-pages,mcp__Notion__notion-update-page,mcp__Supabase__execute_sql,ArtifactData`

Do not explore for other tools. `notion-query-data-sources` (single source) may not load; use the multiple-source
tool as in Step 2.

## Precedence

Bobby in this conversation > this file's **Named overrides** (dated, below) > the Datapoint Filter (its Notion
master text, then the installed copy).

Feedback toggles (Global and BWG Digest Feedback) govern retrieval, layout and formatting; a rule there dated after
this SKILL.md's version overrides this file on those points. They do not change admission, the entry contract or the
auto-load gate. If a toggle would, follow the filter, and report the conflict in the Inputs section until Bobby makes
it a named override here.

**Named overrides:**
- **Universe scope (2026-11-10):** a note qualifies only through a Tier 1-3 name (Step 3). Inside a kept note,
  datapoints on out-of-universe companies are kept only with a clear read-through to a universe name, and the row goes
  on that name.
- **BWG surveys (2026-11-10):** retrieval and wording guidance only (Step 5); the filter's survey rule still decides
  admission.

---

## Step 0 — Feedback page (once per run, first)

Fetch the feedback page once with `mcp__Notion__notion-fetch`. The result is ~350k characters and is saved to a file:
copy it to `feedback.txt` and grep for the toggles below rather than reading it whole. This same fetch serves the
Datapoint Filter's Step 0, so do not fetch it twice.

1. **"Global Feedback to be read by every agent"**: read all sub-toggles (Bobby's Investment Philosophy, Investment
   Criteria, What is a good long / short, Formatting, Readability, Key Files to note, Sourcing). The investment
   philosophy (what is changing, who benefits, who loses, quantified) shapes Callouts and Key Themes; Formatting and
   Readability set dates (YYYY-MM-DD), bolding and impact dots.
2. **"BWG Digest Feedback"**: this skill's own toggle. If it does not exist yet, say so in Inputs ("no BWG Digest
   Feedback toggle on the feedback page") and continue.
3. **Datapoint Filter toggles**: the master text and calibration toggles, as the filter's Step 0 lists them.

Note each toggle's latest dated rule. Any rule dated after this SKILL.md's version applies per Precedence. If the page
cannot be fetched, continue with this file and the installed filter, and say so in Inputs.

## Step 1 — Window

Default: the trailing 24 hours from now (get the time with the current-time tool, or `CURRENT_TIMESTAMP()` in
Snowflake; never guess it). A named date ("for 11/10") means that full calendar day in ET (00:00–23:59 ET, converted
to UTC). A named window ("last 3 days", "since Friday") replaces the default. BWG publishes in batches (often 10:30
UTC and mid-afternoon ET), and Monday runs use "since Friday 00:00 ET" unless Bobby says otherwise, so weekend
publications are not missed. Write the window to `state.md` and state it in the page header.

## Step 2 — Load the standard and the universe

1. Read the Datapoint Filter skill (and its entry contract) and apply its Step 0 using the copy fetched in Step 0.
   Record its version, and whether the Notion master differs from the installed copy.
2. Query the universe with `notion-query-multiple-data-sources`. The tool needs two URLs: pass the universe collection
   plus `collection://350a8833-33de-8078-a0fe-000b4ca83e10` and query only the universe. Pages are capped at 100 rows,
   so page until `has_more` is false:
   `SELECT "Company","Ticker","Sector","Tier" FROM "collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87" WHERE "Tier" <= 3 LIMIT 100 OFFSET <0,100,200…>`
   Save all rows to `universe.json` (a JSON list of the four fields). Do not re-query later in the run. Universe names
   with a blank Sector go in an "Unassigned" section, and the header lists them so the database can be fixed.

## Step 3 — Pull and match the window

1. One Snowflake query for the candidate rows (metadata only, never the long text here):
   ```sql
   SELECT reference_id, published_at, doc_type, report_title, entity_name, entity_ticker,
          is_primary, focus_level, score, has_transcript, portal_link
   FROM SRS_MCP.BWG.ENTITY_TIMELINE
   WHERE published_at >= '<start UTC>' AND published_at < '<end UTC>'
   ORDER BY published_at DESC
   ```
   Save the rows exactly as returned to `bwg_rows.json` (uppercase keys as Snowflake returns them).
2. Run `python3 <skill base directory>/scripts/match_universe.py universe.json bwg_rows.json > matches.json`.
   - A note is **relevant** when a Tier 1-3 name is tagged `primary`, `mentioned` or `insight` (BWG's own focus
     levels). `unmentioned` tags are peers BWG adds that the note never discusses; they never qualify. Industry tags
     ("Semiconductors", "Application Software") are not companies and do not qualify on their own.
   - Matching is by ticker first (exchange suffixes, Korean `A` prefixes and bracketed alternates in the Company cell
     such as "Wistron (3231 TT)" are handled), then by company name. Name-only hits are marked `name (verify)`:
     check each one against the note title before keeping it (e.g. "Delta" is Delta Electronics in the universe, not
     Delta Air Lines; "Samsung" is Samsung Electronics, not Samsung Electro-Mechanics, which is Semco). Numeric-only
     ticker hits across exchanges get the same check.
3. Write every note to `state.md` with a status: `relevant` (with its universe hits), `dropped` (reason), later
   `done`. The header reports notes found, relevant, dropped (with titles) and unread.

If no note is relevant, publish nothing: say so in chat in one line with the count of notes dropped.

## Step 4 — Read each relevant note in full

Newest first. For each note:

1. Pull the note's text from Snowflake in chunks, so no single result is huge (notes run 10k–115k characters):
   ```sql
   SELECT SUBSTR(detail_markdown, <from>, 25000) d, SUBSTR(transcript_markdown, <from>, 25000) t,
          LENGTH(detail_markdown) dl, LENGTH(transcript_markdown) tl
   FROM SRS_MCP.BWG.ENTITY_TIMELINE WHERE reference_id = '<id>' AND is_primary LIMIT 1
   ```
   (if no row has `is_primary`, filter on one matched `entity_ticker` instead; the text is the same on every row of a
   note). Read the synopsis/detail first, then the transcript, advancing `<from>` by 25,000 until both are exhausted.
   Survey notes usually have only `detail_markdown`; Forum notes usually have only a transcript.
2. Also pull, once per note, `THESIS_SUMMARY` and `ENTITY_DATAPOINTS` for the matched universe names. Treat BWG's
   thesis and extracted datapoints as a map of where to look, not as the source: every kept datapoint must be found in
   the note's own text, with its number as the note states it.
3. Extract candidates and apply the Datapoint Filter (Step 5). Append the kept datapoints and their staged rows to
   `notes.md`, plus a one-line theme note (what is changing, who benefits, who loses), mark the note `done`, and work
   from `notes.md` from then on rather than carrying the note text forward.

**Checkpoint publish.** If more than 6 relevant notes and the 6th is `done`, run the stored-evidence check for the
tickers so far, build the page from `notes.md` and publish it (Step 6) with `Status: In progress — X of Y notes read`
at the top; record the page ID in `state.md`; keep reading. Do not reply in chat or pause there. The final publish
replaces that page's content. If the run is cut off, the next run for the same window reads only notes not marked
`done` and updates the same page.

## Step 5 — Extract and filter

Apply the Datapoint Filter to every candidate: keep only what passes its admission test (the strict bar for
qualitative expert comments applies fully here: an expert view without a number passes only with a concrete
consequence such as a delay, a lost or won deal, a guide-relevant change or a quantified shift), word it to the
compression standard, and follow its consolidation rules.

**What BWG is good for (priorities, still filtered):**
- Survey results with a sample size: spend change, price paid, delays experienced, where shifted spend went (always
  state n, e.g. "n=26 IT buyers").
- Partner and reseller pipeline, attainment vs plan, deal timing, push-outs, migration delays.
- Customer budget and allocation shifts between named vendors (share gain/loss read-throughs).
- Pricing, supply constraints, lead times, inventory, capacity, LTAs, prepayments and deposits. These framework flags
  get standalone rows and go in Callouts ("underwrite the deposits, not the RPOs").
- AI monetization evidence: actual pricing, SKU and packaging changes, attach rates, paid adoption, not intent.

**Cuts specific to BWG:** generic industry color, expert biographies and methodology boilerplate, forum polls
("6/10 on AI positioning"), forward-looking opinion with no number or consequence, and restatements of what the
company already reported.

**BWG surveys (Market Insight Surveys).** The filter cuts intention and perception surveys, so most of a survey
fails: "above/below expectations", outlook raised/lowered, holistic competitiveness, likelihood to deploy, expected
renewal outcomes. What passes is what respondents report having done or paid, especially when the survey repeats a
prior wave: spend change, price paid, delays experienced and their length, timelines that moved, where shifted spend
went. Report the wave-over-wave change with both bases (e.g. "73% (n=26) vs 58% (n=31) in July, independent
samples"). A survey can legitimately yield zero rows; say so in Notes read with a one-line verdict.

**Expert type matters.** Weight a 26-respondent survey above a single expert; a partner's own pipeline above a
partner's view of the company's quarter. Say which it is in `primary_source` and set `confidence` per the filter
(directness, expertise, specificity, independence): a single adviser or partner is usually `low`, several independent
participants or a survey with a stated base `medium`.

**Duplicates across notes** (e.g. ORCL in both the Oracle and Workday partner forums): one row per independent
origin; write it once on the page and list both notes.

**Inference:** if a figure is implied rather than stated, prefix the bullet with "(Inferred)" and say so in
`evidence_text`. Inferred rows are held at load.

### Stored-evidence check
Run the filter's Auto-load policy step A for the tickers in `notes.md` (at the checkpoint and before the final
publish). Mark a datapoint that restates a stored event as Remove (duplicate of SB #id); keep revisions and
independent confirmations and name the stored ID they update. Show opposing stored rows beside the new one
(e.g. "Opposing: UBS checks say migration uplift minimal (SB #67349)").

### Sourcing and the staged row
Every page bullet ends with: `— YYYY-MM-DD · Primary: <expert/respondent type, BWG doc type, date held> | Secondary: BWG`
- `primary_source`: who the information came from, e.g. "Oracle license adviser, BWG Forum 2026-11-09",
  "BWG Market Insight Survey, 26 IT buyers/channel (fielded 2026-10-27 to 11-03)", "Former Nutanix sales director
  (BWG Executive Viewpoint)". Use the roles and firms the note gives; never invent names.
- `secondary_source`: "BWG Strategy, <doc type>, YYYY-MM-DD, <report title>, <portal_link>".
- `source_type`: `independent_research` (BWG is an independent expert network; the live enum has no expert-network
  value). If the column rejects it, report the blocked rows rather than substituting.
- `event_date`: BWG's publish date (`PUBLISHED_AT`, ET date), since that is when the attributable source first
  published it. Put the forum date or survey field dates in `primary_source`.
- Everything else follows the filter's nine-field entry contract (exact keys, `field_key` schema keys,
  `field_impact` positive / negative / mixed, `ticker` + `company` beside the row only when `research_id` is null).

## Step 6 — Page

**Title:** `BWG Digest — YYYY-MM-DD` (the date the window ends, ET).

**Header:** window; notes found / relevant / dropped (titles) / unread; Unassigned universe names hit; Datapoint
Filter version; `Supabase: N loaded (IDs a–b) · H held · D duplicates skipped`.

Then these sections, in this order:

**1. 🎯 Callouts.** Three labelled groups, honest-fill (write "None this run" rather than stretching):
- **Most positive:** the 1–3 most model-moving positive datapoints.
- **Most negative:** the 1–3 most model-moving negative datapoints.
- **Inflections:** changes in direction vs the prior wave, prior forum or stored evidence (e.g. "migration timelines
  lengthened for 54% vs 16% in July"), and any LTA, prepayment or deposit flags.

**2. 🔄 Key Themes.** 2–5 themes across the notes, each written as: **what is changing** (quantified where the notes
allow) → **who benefits** → **who loses**, naming universe tickers. Built only from kept datapoints and the notes' own
evidence; cite the datapoint it rests on. This is Bobby's lens (the market misprices change and its magnitude), so a
theme without a quantified change or a clear winner/loser is cut.

**3. 📚 Notes read.** One line per relevant note: doc type, title (linked to `portal_link`), publish time ET,
universe names hit with tier and focus level, and a one-sentence verdict on what it changes, including surveys that
yielded no rows. Tells Bobby which notes to open himself.

**4. 📊 Datapoints by sector.** One section per universe sector, in universe order, only sectors with datapoints;
grouped by ticker. After the load, end each bullet with `SB #id` or `Held: reason`. Removed duplicates get one line
naming the stored ID.

**5. 📥 Staged rows.** Alphabetical per-ticker toggles (`<toggle>TICKER` … `</toggle>`), each holding that ticker's
rows as wrapped plain-text JSON (one `"key": value` per line ending in a trailing backslash, not a code block).

**6. 📥 Inputs.** Everything read and anything that failed, so the run is auditable:
- Feedback page: toggles read (Global sub-toggles, BWG Digest Feedback or "not found", filter toggles), their latest
  dated rule, and any rule applied over this SKILL.md.
- Datapoint Filter version; Notion master vs installed drift, if any.
- Window and query; rows and notes returned; universe row count; match results (name-verified hits and anything
  rejected at that check).
- Notes read in full or partly (with what was not read and why); kept vs removed per note.
- Stored-evidence check scope (research_ids, window, rows read, tickers unresolved).
- **Rule conflicts:** any feedback toggle that conflicted with the filter, and which rule was followed.
- Anything that failed (a fetch, a query, a write).
- The 📤 Supabase load block (filter step D): loaded count and ID range, held rows with reasons, duplicates skipped
  with the stored ID, failures.

**Format rules (from the Global Formatting and Readability toggles):** dates YYYY-MM-DD everywhere; one line per
datapoint where possible, fragment style, numbers first; bold section headers, dates and every model-moving figure
and thesis-critical phrase; impact marker at the start of every bullet (🟢🟢 very positive / structural, 🟢 positive,
🔵 mixed, 🔴 negative, 🔴🔴 very negative / structural); tickers not company names; footer only (never in the title)
with the cost line.

Publish with `mcp__Notion__notion-create-pages`, parent `{"type":"page_id","page_id":"33ba883333de80a6ab40d2ed18985f31"}`,
`allow_async: false`. If the content is too large for one call, create it with header + Callouts + Key Themes + Notes
read, then add sections with `mcp__Notion__notion-update-page`. The final publish after a checkpoint replaces the
whole content (no second page).

This is a multi-name digest, so nothing is filed to thesis pages; single-name follow-ups go through Bobby's other
skills.

## Step 7 — Supabase load (automatic)

Follow the filter's **Auto-load policy** (steps B–D) after the final publish: confirm the destination, gate each kept
row, one multi-row insert, read back, then update the page with `SB #id` / `Held: reason` and the 📤 load block.
Rows already stored fail the increment test in the stored-evidence check, so reruns of the same window do not
duplicate. Skip the insert only if Bobby says "stage only", "dry run", "test" or "don't upload"; the page then shows
each row as `Staged (would load)` or `Staged (Held: reason)`. Loaded rows reach Tech Daily's datapoint views through
its normal refresh from Supabase.

## Step 8 — Tech Daily run record

Write one record with `ArtifactData` action `set` on the Tech Daily URL, collection `bwg_runs`, doc id
`YYYY-MM-DDTHHMM` (run time ET), as soon as the page is published (before the load), then `update` it after the load
(pin the update with the `version` the set returned). Skip this step on a test or dry run.

```json
{
  "run_at": "2026-11-10T09:15-05:00",
  "window": {"start": "<UTC>", "end": "<UTC>"},
  "notion_url": "<page url>",
  "counts": {"found": 6, "relevant": 4, "dropped": 2, "datapoints": 0, "loaded": 0, "held": 0},
  "callouts": {"most_positive": [], "most_negative": [], "inflections": []},
  "themes": [{"changing": "", "benefits": ["TICKER"], "loses": ["TICKER"]}],
  "notes": [{"title": "", "doc_type": "", "published": "", "tickers": ["NVDA", "AMD"], "verdict": "", "link": ""}],
  "datapoints": [{"ticker": "", "sector": "", "sentiment": "", "text": "", "sb": null, "held": null}]
}
```

Each callout entry is `{"ticker", "sentiment", "text", "note", "link"}`. Do not republish the Tech Daily page. If
`ArtifactData` fails, say so in one line; the Notion page and Supabase rows are still the record.

## Step 9 — Reply in chat

Once, at the end, kept short: whether the run completed cleanly (or what failed), the Callouts, the page link, the
`Supabase: …` line, and the cost line last. No step-by-step recap.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
