---
name: "notion-cleaner"
description: "Research organization skill for Bobby Ashkenazi (SRS Investment Management). Takes pasted company notes and/or datapoints from chat, organizes them into the standard thesis page template, and writes or updates a per-company sub-page under the Anthropic Output Notion parent. Use this skill whenever Bobby says \"clean up these notes\", \"organize my notes for [ticker]\", \"organize these sections\", \"build my thesis page for [ticker]\", \"set up a company page for [ticker]\", \"write up [ticker]\", or pastes a block of research notes and asks for them to be organized. Also trigger when Bobby asks to update a specific section like \"update the thesis section for NVDA\" or \"add these datapoints to the CRDO page\". Always prioritize organizing the content Bobby has pasted — do not fetch external data unless Bobby explicitly asks for it.\n"
---

# Notion Cleaner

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

Organizes pasted research notes and datapoints into the standard SRS thesis page template in Notion. Creates or updates a per-company page.

**Guiding principle — reorganize by belief, not by arrival.** A research page accumulates by accretion: notes land in arrival order, the same fact sits in three toggles, and 2024 takes sit next to this week's checks. The clean page has a spine — a stated thesis on top, one canonical datapoint library bucketed by segment then driver, and everything stale demoted into a single Old toggle. Three rules carry the work:

1. **One home per fact** — every datapoint appears once; kill parallel/duplicate structures (per-analyst + per-variable sections covering the same notes, raw row-dumps) and collapse into the single Data Points library.
2. **Bucket by segment, then driver** — Data Points are organized by the company's reported segments first (DRAM → NAND → Shareholder Returns → …), then by driver within (Supply / Demand / Pricing / LTAs / Margins), newest-first, figure bolded.
3. **The 18-month rule** — anything older than ~18 months, or otherwise superseded, moves to a bottom **Old** toggle. Preserved, not deleted.

A well-cleaned page is roughly **half the size** of the messy source with no loss of live signal — the shrinkage is all dedupe and demotion. The full structural spec lives in `references/template-structure.md`.

---

## Inputs

Bobby will provide one or more of the following in the chat:

1. **Raw notes** — freeform text, bullets, excerpts from calls or reports
2. **Datapoints** — in standard format (`mm/dd/yyyy $TICKER name #source` + detail lines) OR as pasted Notion content
3. **Thesis tenets** — listed explicitly (e.g., "tenets: AI compute TAM, HBM share gain, margin inflection") OR already present as sub-toggles in the existing company page
4. **Ticker** — which company this is for
5. **Sections to update** — Bobby may specify one section (e.g., "just clean up the Thesis section") or ask for a full page build

**Default behavior**: Organize and clean what Bobby pastes. Do NOT go fetch additional external data unless explicitly asked.

---

## Output Destination — IMPORTANT

When the job is a **full page clean/reorganization** (the SK Hynix "Revised" use case — Bobby points at an existing messy thesis page and wants it cleaned), create a **new sibling page titled `[TICKER] Thesis - Revised`** next to the source page (same parent as the source thesis page), so the messy original stays intact for comparison. Do **not** overwrite the source page.

When the job is a **smaller append/organize** of pasted notes with no existing page, create one sub-page per company under the **Anthropic Output page (ID: `33ba883333de80a6ab40d2ed18985f31`)**.

If Bobby says to update a section in place on an existing page, do that instead. When unsure which mode, ask in one line.

---

## Step 0 — Read standing rules from Notion

Before doing anything else, read the Notion feedback page to load any standing rules that may affect behavior:

- Feedback page: **OpenClaw Agent Feedback** `33aa883333de817c853ef25feefea41d` (single consolidated feedback page)
- Use the Notion MCP `notion-fetch` tool with this page ID
- ALWAYS read BOTH of these sections and apply every rule found (they override defaults):
  1. **Global Feedback to be read by every agent** — date format (YYYY-MM-DD), data-point format (`Date: YYYY-MM-DD | Source: | summary`), bold important points/headers/dates for skimmability, and the dot scale (🟢🟢 very positive, 🟢 positive, no dot mixed, 🔴 negative, 🔴🔴 very negative)
  2. **Notion Cleaner Feedback** — this skill's own section (General Rules, Output, the full key-section template, and the good/bad formatting examples)
- The SK Hynix page in the Notion Cleaner "Examples of good formatting" toggle is the canonical structural target

---

## Step-by-Step Workflow

### Step 1 — Identify the company and scope

Extract the ticker and company name from Bobby's message. Confirm which sections to populate:
- If Bobby says "full page" or pastes a lot of content with no section specified → populate all relevant sections
- If Bobby specifies a section (e.g., "organize the thesis") → only write that section
- If unsure, ask before proceeding

### Step 2 — Locate the source page / check for an existing page

**Full-clean mode (Bobby points at an existing messy thesis page):** fetch the source page and walk **every nested page and toggle** — the same exhaustive read the thesis-builder does. The messy page typically has duplicate/parallel structures (a per-analyst toggle, a "Data Points by Variable" toggle, a Supabase row-dump, the same pricing table in three places); inventory all of them so you can dedupe into one library. Note the source page's parent so the Revised page lands as a sibling.

**Append mode (pasted notes, maybe an existing page):** search under the Anthropic Output parent for a sub-page matching the ticker:

```
notion-search: query="[TICKER] [Company Name]", page_url="33ba883333de80a6ab40d2ed18985f31"
```

- **If found**: fetch to read existing content, especially the Thesis section, for pre-existing tenets/structure.
- **If not found**: create a new sub-page (Step 3).

### Step 3 — Create the page

**Full-clean mode:** create a new page titled `[TICKER] Thesis - Revised` as a **sibling of the source page** (same parent), leaving the messy original intact:

```
notion-create-pages:
  parent: { page_id: "<source page's parent id>" }
  pages: [{
    properties: { title: "[TICKER] Thesis - Revised" },
    content: <full cleaned page — see references/template-structure.md>
  }]
```

**Append mode (no existing page):** create a sub-page under Anthropic Output using the standard template scaffold:

```
notion-create-pages:
  parent: { page_id: "33ba883333de80a6ab40d2ed18985f31" }
  pages: [{
    properties: { title: "[TICKER] — [Company Name]" },
    content: <full template scaffold — see references/template-structure.md>
  }]
```

See `references/template-structure.md` for the full section definitions and scaffold.

### Step 4 — Identify thesis tenets

Thesis tenets are the sub-toggles inside the Thesis section. Source them in this priority order:

1. **Bobby specifies them inline** in his message (e.g., "tenets: X, Y, Z") → use as the starting point, but feel free to refine wording
2. **Already exist on the page** as toggle headings → read them, then consolidate, rename, split, or merge as needed to best fit the content
3. **Infer from the content** → extract 3–6 clear, distinct investment theses from the pasted notes

You have full editorial discretion over tenets — create new ones, consolidate redundant ones, rename vague ones. You do not need to ask Bobby's permission to restructure tenets. Always include a "Bear Case / Risks" tenet.

### Step 5 — Parse, dedupe, classify, and demote

Read all content (pasted notes, or the full source page in full-clean mode). For each item:

- **Normalize dates** to `MM/DD/YYYY`.
- **Clean up language**: fix grammar, remove filler, tighten to active voice — preserve meaning and every specific number exactly.
- **Apply the 18-month rule first.** Tag each item live vs. Old. Anything older than ~18 months from today, or superseded by a newer datapoint, is destined for the **Old** toggle, not the live sections. (Recency bias is the point — the live page reflects the current state.)
- **Classify** each live item into the right section. The best 3–5 pieces of evidence per tenet go to **Thesis**; everything else distinct goes to the **Data Points** library.
- **Bucket Data Points by segment, then driver** — top level = the company's reported segments (e.g. DRAM / NAND / Shareholder Returns), second level = drivers (Supply / Demand / Pricing / LTAs / Margins). Sort newest-first within each leaf; bold the figure; tag the primary source.
- **Dedupe — one home per fact.** Each datapoint appears once. Collapse parallel structures: if the source had the same facts in a per-analyst toggle and a per-variable toggle and a row-dump, merge into the single library and keep one copy of each fact at its highest-tier source. This is the bulk of the work in a full clean.
- **Write the Summary Pitch.** At the top of Thesis, distill the view into claim-plus-math lines organized by tenet/driver (see template-structure.md). This is the spine.
- **Flag ambiguous items**: if you can't confidently classify or date something, note it at the end and ask Bobby.

### Step 6 — Write to Notion

Use `notion-update-page` (preferred for existing pages) or the initial `notion-create-pages` content to write each section.

**GLOBAL FORMATTING RULE — only the large section toggles are visible.** When the page is collapsed, Bobby should see only the `##` section toggles (Business Description, What Matters, Thesis, Questions, Data Points, Valuation, Contacts, Metrics and Disclosures, Data Sources, **Old**) and nothing else. So every section's body is wrapped in a nested `<details>` sub-toggle; no bullets/prose/intro lines sit loose under a `##` heading; and there are NO `---` dividers or maintainer/intro lines between sections (a single timestamp footer at the very bottom is fine). See `references/template-structure.md` for the full scaffold.

**Business Description** is a SINGLE toggle. Its sub-sections (Revenue Segmentation, Customers, Value Proposition, Competitive Advantage, Industry, TAM, Value Chain) are rendered as **bolded bullet-group headers inside that one toggle** — NOT as seven sibling toggles. Lead with the plain-English product description.

**Thesis section format** — leads with a **Summary Pitch** (claim-plus-math lines, organized by tenet/driver), then a Conviction Summary toggle, then per-tenet toggles, Risks last:
```
## Thesis {toggle="true"}

<details>
<summary>Summary Pitch</summary>

- **[Driver/tenet]**
  - [Claim + quantified mechanism / valuation bridge — lead with the number]
</details>

<details>
<summary>Conviction Summary — [X]/10 overall</summary>

[Overall conviction call + conditional band.]
</details>

<details>
<summary>[Tenet Name] — Conviction [X]/10</summary>

[1-2 sentence takeaway — the conclusion.]

- [MM/DD/YYYY] **Bold key figures.** Clean evidence text (Source)
</details>

<details>
<summary>Risks</summary>

[1-2 sentence summary of key risks.]

- [MM/DD/YYYY] Risk or negative datapoint (Source)
</details>
```

**Data Points** are bucketed **by segment, then by driver** (e.g. DRAM → Supply/Demand/Pricing/LTAs; NAND → …), newest-first within each leaf, figure bolded, primary source tagged, ⚠ on negative/mixed. One home per fact — dedupe across any parallel structures the source page had.

**Old** is the bottom section toggle: everything >18 months or superseded, demoted into nested sub-toggles (Old Lessons, Old Earnings, Old Models). Preserved, not deleted, not re-polished.

### Step 6.5 — Integrity check & reconciliation

Before confirming, run a reconciliation pass so nothing gets silently dropped in the clean. This is a full-clean-mode step (source page → Revised page); in append mode, run the lighter version (checks 2, 4, 6 only).

Counts are a **reconciliation tool, not a target** — the clean deliberately dedupes and demotes, so raw-in will not equal clean-out, and that is correct. The goal is that the *delta is explainable*, never that the numbers match. Do not pad the page to hit a number.

Run these checks:

1. **Count reconciliation.** Count datapoints on the source (live + any row-dumps/Supabase bank) and on the Revised page (live buckets + Old, counted separately). Do the same for questions. Emit a one-line ledger per section, e.g.:
   `Data Points: 71 live + 19 Old = 90 unique (from ~310 raw source rows incl. Supabase bank; deduped/demoted). Questions: 62 across 4 sections (from ~95 raw, deduped).`
   The current/Old split matters more than the total — it shows the demotion, not just the sum.

2. **Coverage / "not carried over" accounting.** The real failure mode is a fact vanishing, not a wrong count. For any source bucket that collapsed to zero, or any item deliberately dropped, write one line saying why: *duplicate*, *>18mo → Old*, *superseded by [newer]*, or *rolled into Tenet X*. A visible decision beats an invisible deletion.

3. **Tenet mapping (both directions).** Every tenet has ≥1 supporting datapoint, and every live datapoint maps to a tenet/segment bucket. Any unmappable items go in an explicit **"Other / Unmapped"** catch-all — never dropped. Flag any tenet left with zero datapoints and any `(to populate)` placeholders still sitting in the Thesis.

4. **Date-cutoff integrity.** Nothing older than ~18 months sits in a live section, and nothing recent is stranded in Old. Spot-check the oldest live row and the newest Old row.

5. **Bear/risk parity.** Count ⚠ / negative rows on source vs. Revised. A synthesis pass tends to over-prune negatives — confirm the bear case and risk datapoints survived the transfer.

6. **Format compliance.** Every datapoint row has a date and a source per the Global Feedback format (`Date: YYYY-MM-DD | Source: | summary`); dates are YYYY-MM-DD; figures bolded; ⚠ on negative/mixed. Flag rows missing a date or source.

Write the count ledger (check 1) and the "not carried over" notes (check 2) into a collapsed **`<details><summary>Integrity check</summary>`** sub-toggle at the very bottom of the page, just above the timestamp footer, so the reconciliation travels with the page and the next run can diff against it. Surface checks 3–6 as issues to Bobby in the Step 7 summary (and fix in place where clear-cut, e.g. an unmapped datapoint or a stray placeholder).

### Step 7 — Confirm and summarize

After writing, tell Bobby:
- Which sections were updated
- How many datapoints were placed in each section
- The integrity-check ledger (counts: live + Old, source vs. Revised) and anything the reconciliation flagged — dropped-to-zero buckets, empty tenets, `(to populate)` placeholders, risk-row parity, format gaps
- Any items that were unclear or couldn't be classified
- The Notion page URL

---

## Key Rules

- **Reorganize by belief, not arrival** — stated thesis on top, one canonical datapoint library, stale demoted. The three rules: one home per fact; bucket by segment then driver; 18-month → Old.
- **Only large section toggles are visible** — every section body nests in a `<details>` sub-toggle; no loose bullets/prose under a `##` heading; no `---` dividers or intro lines between sections
- **One home per fact** — every datapoint appears exactly once; collapse parallel/duplicate structures (per-analyst + per-variable sections, row-dumps, the same table repeated) into the single Data Points library; cite the highest-tier source once
- **18-month rule** — anything older than ~18 months, or superseded, moves to the bottom **Old** toggle; preserved, never deleted, not re-polished
- **Never delete live content** — demote to Old rather than dropping
- **Integrity check before confirming** — reconcile datapoint/question counts (source vs. Revised, live vs. Old) and write the ledger + "not carried over" notes into an `<details>Integrity check</details>` toggle above the footer; verify every tenet has ≥1 datapoint and every datapoint maps to a bucket (unmappable → explicit "Other / Unmapped"); confirm risk/⚠ rows survived and dates/sources are format-compliant. Counts are a reconciliation tool, not a target — the delta must be explainable, never padded to match.
- **Preserve all numbers exactly** — do not round, interpret, or paraphrase specific figures
- **Newest entries at top** within every toggle
- **Summary Pitch leads the Thesis** — claim-plus-math lines organized by tenet/driver (the spine of the page); per-tenet toggles below, each with a 1-2 sentence takeaway; Risks tenet last; overall conviction in its own "Conviction Summary" toggle
- **Data Points bucket by segment then driver** — top level = reported segments (DRAM/NAND/…), second level = drivers (Supply/Demand/Pricing/LTAs/Margins); newest-first, figures bolded, primary source tagged, ⚠ on negative/mixed
- **Business Description** is ONE toggle holding its sub-sections as bolded bullet groups — NOT sibling toggles; only populate sub-sections that have content
- **Questions** has two sub-toggles: open Questions (organized by topic) and Answered Questions (structural one-timers)
- **Metrics and Disclosures** has two sub-toggles: Long-term guidance and Quarterly disclosures
- **Contacts** content sits inside a "Contacts" sub-toggle
- **Lessons** sub-toggle sits at the bottom of the live content (above Old); superseded lessons go to Old
- **Primary source attribution** — credit the underlying source, never the sell-side sender who forwarded it
- **Full-clean output** is a new `[TICKER] Thesis - Revised` sibling page; the messy original stays intact. A good clean is ~half the source's size with no lost live signal.
- If Bobby asks to update only one section, leave all other sections untouched
- End every skill output with a timestamp footer line at the very bottom: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`

---

## Reference Files

- `references/template-structure.md` — Full section definitions, format specs, and Notion Markdown scaffold
- `references/formatting-rules.md` — Date normalization, language cleanup, and classification heuristics

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
