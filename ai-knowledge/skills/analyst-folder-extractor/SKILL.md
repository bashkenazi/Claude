---
name: analyst-folder-extractor
description: "Extracts Supabase-ready investment data points from the three analysts' dedicated Outlook folders (named Poojan, Rebecca, Adish) for Bobby Ashkenazi (SRS Investment Management). Sweeps each named folder over a lookback window (default 7 days), applies Bobby's shared Datapoint Filter skill (admission test, compression standard, nine-field entry contract), publishes one combined, human-readable page to the Anthropic Output Notion parent, and auto-loads qualifying rows to Supabase. Always use this skill when Bobby says \"run the analyst folder extractor\", \"extract from the analyst folders\", \"pull datapoints from Poojan/Rebecca/Adish\", \"extract my team's emails\", \"run the team extractor\", or names one or more of the three analyst folders and asks for datapoint extraction over a given period.\n"
---

# Analyst Folder Extractor

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads until the final output is delivered. It is an **estimate** (the chat environment exposes no token meter), so always label it "est." and never present it as exact.

- **Tool calls (N):** count every tool call: MCP tools, Outlook/Notion/Slack, search/fetch, bash, file and skill reads.
- **In:** for every tool result and every file or skill read, add its approximate size in tokens: characters ÷ 4 for prose, characters ÷ 3 for tables, JSON or number-dense output. Use any size the tool reports (bytes, characters); otherwise estimate from length.
- **Out:** add the approximate size of everything written: tool inputs (page bodies, SQL, JSON, file contents) plus chat replies.
- Round to the nearest 1k (use 0.1k under 10k).
- **Report it** in the timestamp footer and as the last line of the chat reply: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`. If this skill otherwise has no footer, add this line at the end of its output.
- **Multi-turn runs** (a confirm or "continue" step): carry the tally forward and report the cumulative total.
- **Sub-step runs:** if this skill is being run inside another skill, do not print a separate line; the parent skill's tally includes this work.

Sweeps the three analyst Outlook subfolders, extracts qualifying evidence rows, publishes them as one combined
Notion page under Anthropic Output, and loads qualifying rows to Supabase `research_evidence` automatically under
the filter's Auto-load policy (Bobby, 2026-10-27; replaces the earlier stage-only rule).

Selection, wording and the row format come from the shared `datapoint-filter` skill. This skill adds the folder
sweep mechanics and analyst attribution. (The older notes-extractor ruleset was retired on 2026-10-21.)

---

## Step 0 — Set lookback window (default 7 days)

**Default lookback is 7 days.** If Bobby states a different window in his request (e.g. "last 24
hours", "14 days", "since Monday"), use that instead. Apply the same window to all three folders
unless Bobby specifies per-folder windows.

---

## Step 1 — Load the Datapoint Filter (required)

Read the `datapoint-filter` skill's SKILL.md (listed in available skills, e.g.
`/mnt/skills/plugins/datapoint-filter/SKILL.md`) and its `references/entry-contract.md` before processing any
content, and run its Step 0 (one fetch of the OpenClaw Agent Feedback page for the skill master and calibration
toggles). It is the source of truth for Keep/Remove, wording, the row format and the auto-load gate. If the skill cannot be
found, stop and tell Bobby; never filter from memory or an old copy. Record the filter version in the Processing
Summary.

**Precedence (same in every extraction skill):** Bobby in this conversation > this file's **Named overrides**
(listed and dated below) > the Datapoint Filter (its Notion master, then the installed copy). This skill's feedback
toggles govern retrieval, layout and formatting; they do not change admission, the entry contract or the auto-load
gate. If one would, report the conflict in the Inputs section and follow the filter until Bobby makes it a named
override.

**Named overrides:**
- **Cut Log** (Bobby): this skill details rejected items on the page (see Step 6), overriding the filter's default
  of counts only.

---

## Step 2 — Load reference pages

Fetch the Coverage Universe page (`343a883333de818f9ad3d23e23b9556d`) with `notion-fetch` before extracting.
(The old Field Keys page is superseded: `field_key` uses the filter's six schema keys.) Do **not** restrict
extraction to the coverage universe — extract for any ticker whose economics the content moves. The coverage universe is
context, not a whitelist.

---

## Step 3 — Sweep the three analyst folders

Each analyst has a **dedicated Outlook folder named by first name**: `Poojan`, `Rebecca`, `Adish`.
Read each folder directly. On this Outlook setup, name-/sender-level *searches* frequently return
zero results even when mail exists, so resolve each folder's stable ID once and read by ID.

### Access method
1. Call `mail:///folders/` to get the full folder list.
2. Match the three folders by name (`Poojan`, `Rebecca`, `Adish`) and capture each stable folder ID.
3. Read each folder via `mail:///folders/[folder-ID]`, filtered to the lookback window (Step 0).
4. Fetch each qualifying email via `mail:///messages/[message-ID]` and read the full body.

The analysts' own addresses, for reference / sender confirmation:
Poojan `poojan.jhaveri@srsfund.com` · Rebecca `rebecca.chen@srsfund.com` · Adish `adish@gurbax.net`.

### Cached folder IDs (resolved 2026-06-04)

| Analyst | Folder | Folder ID |
|---------|--------|-----------|
| Poojan Jhaveri | Poojan | `AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQBGpSOwV1METZVyeRve5fuCAAAEz0oAAAA=` |
| Rebecca Chen | Rebecca | `AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQB-DsGDSHvhSIf7qwd1XBfUAAL2m6xgAAA=` |
| Adish Uberoi | Adish | `AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQB-DsGDSHvhSIf7qwd1XBfUAAPlPT97AAA=` |

Folders can also be addressed by name (`Poojan`, `Rebecca`, `Adish`) via the
`outlook_email_search` `folderName` parameter, which is case-sensitive to the exact folder name.
Prefer the cached IDs; fall back to name if IDs change.

Process each folder in sequence; do not skip emails. Attribute every kept row to the `analyst`
whose folder it came from (Poojan / Rebecca / Adish).

---

## Step 4 — Extract evidence rows

For each email, pull candidate datapoints. Run the filter's **stored-evidence check** (Auto-load policy, step A)
once for all tickers across the three folders, then apply the admission test with the stored rows in view, and stage
each kept datapoint as one row that follows its entry contract
exactly: the nine fields only (`research_id`, `field_key`, `evidence_text`, `event_date`, `field_impact`,
`primary_source`, `secondary_source`, `source_type`, `confidence`), plus `ticker` and `company` only when
`research_id` is null. No other fields: `analyst` and the old `data_type` are not staged.

Skill-specific values:
- **`source_type`** — classify the underlying source, never the delivery channel: broker research an analyst
  forwards is `sell_side`, a company disclosure is `company`, press is `news`, an independent research firm is
  `independent_research`. Use `email` only when the analyst's own email is the origin (their own check or meeting
  notes with no other cited source).
- **`primary_source` / `secondary_source`** — per the filter: the entity that generated the data is primary; a
  sell-side analyst or firm who relayed it is secondary. If the analyst's own email is the origin, primary is
  "<Analyst> (SRS) notes, YYYY-MM-DD" and `secondary_source` is null.
- **Analyst attribution** — show which folder the row came from (Poojan / Rebecca / Adish) on the readable page,
  outside the JSON.

---

## Step 5 — Dedup checks

Apply the filter's consolidation rules (one event is one event; relays are not corroboration) across all three
folders, and its exclusions (earnings recaps and consensus restatements are cut). Label inference in
`evidence_text` as the filter requires; never assign a ticker the source does not support.

---

## Step 6 — Publish one combined Notion page

Create a single new child page under **Anthropic Output** (`33ba883333de80a6ab40d2ed18985f31`):

- **Title:** `Analyst Folder Extractor — {window} — {YYYY-MM-DD}`
  (e.g. `Analyst Folder Extractor — last 7 days — 2026-06-04`)
- Use `notion-create-pages`.

Page structure:

```
## Summary
{N} rows staged from {window}. By analyst: Poojan {n}, Rebecca {n}, Adish {n}.
{N_cut} rows cut. Tickers covered: {list}. Datapoint Filter version: {version}.

## Staged Rows — JSON
{full JSON array of all kept rows (entry-contract fields only), for Supabase staging}

## Staged Rows — Readable
For each row, plain-markdown (NOT a JSON code block — those render unreadable in Notion).
Lead each row with a **sentiment dot** mapped from `field_impact`, then the bolded ticker:

  {dots} **[TICKER]** | [field_key] | [confidence] | [analyst] | SB #[id] or Held: [reason]
  > [evidence_text — bold the key numbers / the single most important phrase]
  📌 Primary: [underlying source] | Secondary: [firm/person or —] | Date: [event_date]

**Dot scale** (the filter's display convention; the staged `field_impact` stays positive / negative / mixed):
- 🟢🟢  broad/structural positive
- 🟢    positive
- 🔵    mixed
- 🔴    negative
- 🔴🔴  broad/structural negative

**Bolding rules** (readability):
- Always bold the **ticker**.
- Within `evidence_text`, bold the load-bearing figures or the single most important phrase
  (the number/claim a reader scans for) — not the whole line. One or two bolds per row.
- Group the readable section by analyst (### Poojan / ### Rebecca / ### Adish) so each person's
  output reads as a block.

## Cut Log
For each cut row: ticker | field_key | evidence_preview (≤40 words) | cut_reason
(Named override of the filter's default of not detailing rejected items: Bobby reviews cuts for this skill.)

## Processing Summary
Folders swept (with resolved IDs) · emails reviewed · emails skipped (+reason) · window used ·
stored-evidence check scope · 📤 Supabase load block (per the filter's Auto-load policy, step D).
```

---

## Step 7 — Load to Supabase (automatic)

Follow the filter's **Auto-load policy** (steps B–D) once the page is published: gate each kept row, insert the
qualifying ones, read them back, then update the page with `SB #id` / `Held: reason` and the 📤 Supabase load block.
Skip this step only if Bobby says "stage only", "dry run" or "don't upload" for this run.

---

## Quality checklist (run mentally before publishing)

- [ ] Lookback window confirmed and applied to all three folders
- [ ] All three named folders (Poojan, Rebecca, Adish) read by stable folder ID
- [ ] Datapoint Filter skill read; version recorded in the Processing Summary
- [ ] Every row matches the filter's entry contract (nine fields; schema `field_key`; 3-value `field_impact`)
- [ ] Every row attributed to its originating analyst on the readable page
- [ ] Email sender/firm is secondary; underlying data source is primary; `source_type` is the origin, not `email` by default
- [ ] One combined page, readable section uses plain markdown (no JSON inside toggles)
- [ ] Stored-evidence check ran before admission; its scope is in the Processing Summary
- [ ] Load gate applied; loaded rows read back; every readable row shows `SB #id` or `Held: reason`
- [ ] Chat reply ends with the `Supabase: N loaded …` line

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
