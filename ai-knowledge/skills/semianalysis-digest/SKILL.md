---
name: "semianalysis-digest"
description: "SemiAnalysis research digest workflow for Bobby Ashkenazi (SRS Investment Management tech/semiconductor analyst). Reads the Notion feedback page for standing rules, sweeps the SemiAnalysis Outlook folder for emails from email@semianalysis.com over the last 7 days, extracts structured investment data points, publishes a formatted digest to Notion led by a THEMES section, and auto-loads qualifying rows to Supabase. Always use this skill when Bobby says \"run the semianalysis digest\", \"run semianalysis\", \"run SA\", \"digest semianalysis\", \"what's new from semianalysis\", or any phrase implying he wants the SemiAnalysis folder processed (as opposed to the Tech Specialist or Research folders). Also trigger when Bobby asks to summarize SemiAnalysis emails or extract the latest SemiAnalysis themes and datapoints.\n"
---

# SemiAnalysis Digest Skill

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

## Overview

This skill processes SemiAnalysis research emails. It mirrors the daily email-digest workflow but reads the
**SemiAnalysis** Outlook folder, defaults to a **7-day** lookback, and prepends a **THEMES** section that
identifies the most important shifts, the companies that benefit and lose, and the quantified business impact.
All other sections match the standard email digest.

---

## Step 0 — Read standing rules from Notion

Bobby's fixed references (no other Notion reference pages):

| Reference | Location |
|---|---|
| Rules + reference files | **OpenClaw Agent Feedback** — https://app.notion.com/p/OpenClaw-Agent-Feedback-33aa883333de817c853ef25feefea41d |
| Output parent | **Anthropic Output** — https://app.notion.com/p/Anthropic-Output-33ba883333de80a6ab40d2ed18985f31 |

**Datapoint Filter (required).** Before extracting, read the `datapoint-filter` skill's SKILL.md (listed in available
skills, e.g. `/mnt/skills/plugins/datapoint-filter/SKILL.md`) and its `references/entry-contract.md`. It is the
admission test, compression standard and nine-field entry contract, and its Step 0 loads the Notion skill master and
the "Datapoint Filter" calibration toggle from the same page fetch below. If the skill cannot be found, stop and tell
Bobby; never filter from memory or an old copy. Record the filter version in the Processing Summary.

Fetch the feedback page once with `notion-fetch`. It is large (~250k chars) and saves to a file: parse it on disk and
pull only the toggles you need **by searching their titles** (titles are stable; positions are not). Read:

- **Global Feedback to be read by every agent** — philosophy, formatting, readability, sourcing
- **SemiAnalysis Digest Feedback** and **SemiAnalysis runs — formatting preferences**
- **GLOBAL EXTRACTION & SCORING STANDARD**, **Evidence_text compression rules**, **DAILY CALLOUT BLOCK STANDARD**
- Rules A–D inside **Tech Specialist Digest - feedback continued**

If a toggle title has changed, search for its key words before concluding it is gone, and note any missing toggle in
the Processing Summary.

**Precedence (same in every extraction skill):** Bobby in this conversation > this file's **Named overrides**
(listed and dated below) > the Datapoint Filter (its Notion master, then the installed copy). This skill's feedback
toggles govern retrieval, layout and formatting; they do not change admission, the entry contract or the auto-load
gate. If one would, report the conflict in the Inputs section and follow the filter until Bobby makes it a named
override.

**Named overrides (beat the filter where they conflict):**
- **SemiAnalysis forecasts admissible** (Bobby, 2026-10-20): see Section 1.
- **No universe filter** (Bobby, 2026-10-20): see Step 2.

**Known standing rules (as of last update):**
- **Rule A**: Frontier AI model launches with covered-stock implications → elevated priority in Section 1
- **Rule B**: M&A or strategic investments involving covered names → go in Top Stories even without dollar figures
- **Rule C**: Adjacent competitive moves affecting covered cloud names MSFT and ORCL → go in Top Stories
- **Rule D**: Stock pitches as plain bullets only — no JSON or code blocks

This skill has **no universe filter** (see Step 2). Where Rules A–C say "covered" name or ticker, read it as any
company whose revenue, margins, competitive position or shareholder returns move.

## Step 1 — Retrieve emails from the SemiAnalysis folder

All SemiAnalysis emails arrive from **email@semianalysis.com** and route to the **SemiAnalysis** Outlook subfolder
— NOT the Inbox or Deleted Items.

### Reliable folder access method

1. Call `mail:///folders/` to get the full folder list and find the stable folder ID.
2. The confirmed SemiAnalysis folder ID is:
   `AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQB-DsGDSHvhSIf7qwd1XBfUAAVFx8cwAAA=`
3. Access the folder directly via `mail:///folders/[folder-ID]`.
4. Fetch individual emails via `mail:///messages/[message-ID]`.

**Warning:** Domain-level sender searches frequently return zero results even when emails exist. Always use the
folder-ID approach — do not rely on sender searches.

### Sender

| Source | Email address |
|---|---|
| SemiAnalysis | email@semianalysis.com |

Filter to emails received in the **last 7 days** by default (unless Bobby specifies a different window). Read the
full body of each qualifying email — SemiAnalysis posts are long-form, so parse the whole thing, not just the intro.
The dense "Core Research" / "Core Research Expanded" weeklies in particular pack many discrete datapoints; mine them
fully.

**Always skip (no extractable narrative content):**
- GPU Daily Dashboard and any "...Dashboard" emails (price/quote dashboards — body carries no narrative)
- Webinar invites and "Webinar Recap" emails
- "API Updates", "ChipBook", and other product/admin notices
- Pure model-download announcements with no executive summary or body content

If a skipped email is a model *introduction* that DOES carry an executive summary with figures (e.g. "Introducing the
Smartphone Wafer Demand Model"), it is NOT a dashboard — extract it normally.

**Body parsing:** `json.loads(d[0]['text'])` → access `body.content` → strip HTML with
`re.sub('<[^>]+>',' ',body)` + `html.unescape()`.

---

## Step 2 — Scope and entry reference

**No universe filter.** Extract for **every company** SemiAnalysis discusses whose revenue, margins, competitive
position or shareholder returns move — public or private, in or out of Bobby's Companies database. Do not load the
Companies database to filter. Admission is decided only by the Datapoint Filter (Step 0), not by which company is
named.

Consequence for loading: companies without an existing `research.id` are held, not loaded (the Supabase reference
forbids creating company records). Stage them with `research_id: null`, mark them `Held: no research_id`, and list
them under **Unresolved mappings** in the Processing Summary so Bobby can decide whether to add them.

**Stored-evidence check:** after extracting candidates and before admission, run the filter's Auto-load policy step A
once for every resolved ticker in the run, so the increment test sees what is already in Supabase.

**Entry structure:** follow the Datapoint Filter's entry contract (Step 0).

**Local files:**
- `references/extraction-rules.md` — section qualification rules
- `references/examples.md` — good/bad entries, source attribution, evidence_text style

**Fallback:** if a Notion fetch or query fails, use the installed filter skill and the matching local file, and say so in the Processing Summary.

## Step 3 — Extract and format digest

**Page layout — one toggle per email** (per "SemiAnalysis runs — formatting preferences"):

1. **THEMES** — the only cross-email section; leads the page (rules below).
2. **One toggle per qualifying email**, newest first, titled `YYYY-MM-DD — <subject line>`. Inside each email's
   toggle, nested sub-toggles in this order, omitting any that are empty:
   **Data Points** (Section 1) → **Stock Pitches** (Section 2) → **Top Stories** (Section 3) → **Flagged Items**
   (Section 4).
3. **Processing Summary** (Section 5) — the last toggle, covering all emails.

Every datapoint, pitch, story and flag sits under the email it came from; nothing from one email appears inside
another's toggle. **Duplicates across emails:** a development covered by two or more emails is staged once, under the
earliest email (by received time, including same-day emails); each later email's toggle notes "see <date> <short
title>" in one line rather than repeating it. Incremental new facts in a later email still get their own row there.

### SECTION 0 — THEMES  *(SemiAnalysis-specific, leads the digest)*

Identify the most important themes across all swept SemiAnalysis emails. A theme is a structural shift in the
industry — an architecture change, a supply/demand inflection, a capex reallocation, a process/packaging
transition, a new competitive vector — not a one-off datapoint.

For each theme (aim for the 2–5 that matter most), write:

**[Theme title]**
- **What's changing:** 1–3 sentences on the shift and why it matters now.
- **Beneficiaries:** `[TICKER]` — how they win + quantified impact (see rule below). One line per name.
- **Losers:** `[TICKER]` — how they lose + quantified impact. One line per name.

**Quantification rule (combination of model-line precision + SemiAnalysis-only numbers):**
- When possible, tie impact to a **specific model line** — units, ASP, segment revenue, content/box, WFE dollars,
  margin bps — e.g., "+~$300M to networking segment rev (≈3% of FY27 sales)" or "−150bps gross margin from ASP
  erosion."
- Only attach a **hard number when SemiAnalysis itself supplies it** (or it derives mechanically from a figure they
  give). Do **not** invent magnitudes. If SemiAnalysis gives no number, state direction and rough magnitude in
  words ("modest tailwind", "material multi-quarter headwind") and the model line it flows through, without a
  fabricated figure.
- Each theme names the email(s) it draws on (date + subject) so Bobby can jump to that email's toggle.

### SECTION 1 — DATA POINTS

Lives inside each email's toggle. Extract specific, modelable data points **exhaustively** — every qualifying
datapoint on any company, not only the names featured in the Themes section.
SemiAnalysis weeklies routinely reference dozens of tickers in passing (a node split, a unit estimate, a
share figure, a capacity number); each qualifying figure gets its own row. Do not let the Themes section substitute
for full Section 1 coverage — Themes is the synthesis layer, Section 1 is the complete capture.

Within each email, organize by sub-sector (AI/GPU → Memory → Semicap → Foundry → Networking → Optical → Power/DC → Cloud/Software →
Substrates/Connectors → MLCC). Each data point must have at least one specific number, timing, or price target. See
`references/extraction-rules.md` for keep/cut rules.

Stage each datapoint as one JSON object in `datapoints.json` (the Supabase staging artifact), following the Datapoint
Filter's entry contract exactly: nine fields, schema `field_key` (`growth_driver`, `margin_driver`, `competition`,
`shareholder_return`, `tam`, `risk`), `field_impact` positive / negative / mixed, `ticker` + `company` only when
`research_id` is null. SemiAnalysis-specific values:

- `event_date`: the SemiAnalysis publication date (YYYY-MM-DD), never the period the figure describes.
- `source_type`: `"independent_research"` for SemiAnalysis's own analysis or model (changed 2026-10-27: the earlier
  `"semianalysis"` value is not in the live `source_type_enum`, and the Supabase reference names SemiAnalysis as
  `independent_research`). When SemiAnalysis relays another origin, `source_type` follows that origin (`company`,
  `news`, `sell_side`). Email is only the delivery channel and is never the `source_type`.

**Source attribution rule (SemiAnalysis-specific):**
- SemiAnalysis's own analysis or model → `primary_source` = `"SemiAnalysis — <article title>"`,
  `secondary_source` = the delivering email (`"SemiAnalysis email — <subject> — YYYY-MM-DD"`).
- SemiAnalysis relaying a distinct origin (TrendForce price, SEC filing, management quote) → that origin is
  `primary_source`; the SemiAnalysis article is `secondary_source`. One origin per row.

Style guide for `evidence_text`: follow the **Evidence_text compression rules** toggle — lead with the number, keep
the comparison basis, no filler or source duplication, what was said only; length follows fact density.

**Admission override for this skill (Bobby, 2026-10-20) — beats the Datapoint Filter where they conflict:**
- **SemiAnalysis forecasts are admissible by default.** Keep SemiAnalysis model outputs (revenue, capex, units, ASPs,
  share, capacity, WFE by vendor) even as static levels — SemiAnalysis is independent and often far from Street
  consensus, which is the value. State in `evidence_text` that it is a SemiAnalysis forecast and include the
  comparison to consensus or to SemiAnalysis's prior forecast whenever given.
(Cost of capital as fundamental evidence and the standard cuts, such as earnings recaps, relays, opinion and price
moves, now live in the Datapoint Filter.)

**Do NOT include stock pitches in this section.**

### SECTION 2 — STOCK PITCHES

Include only when SemiAnalysis makes a clear long/short call or a strongly framed directional view on a
company. **Rule D — plain bullets only. No JSON or code blocks.**

**[TICKER]** — [Long / Short] — SemiAnalysis
- Bullet 1 with thesis and supporting data
- Bullet 2
- Catalyst: [if mentioned]

### SECTION 3 — TOP STORIES

One entry per notable development — supply chain, competitive dynamics, customer behavior, product/process
transitions, M&A (Rule B), adjacent cloud moves (Rule C). Format:

```
SemiAnalysis — [Ticker(s)]
[2-3 sentence summary of the key development and why it matters]
```

### SECTION 4 — FLAGGED ITEMS

Posts or passages with high-conviction, counter-consensus, or notably timely commentary. One line each:

```
SemiAnalysis — [Subject / topic] — [one sentence on why it stands out]
```

### SECTION 5 — PROCESSING SUMMARY

```
Emails in window: [N total from email@semianalysis.com] — reviewed [R] + skipped [S]  (R + S must equal N)
Emails reviewed:
• SemiAnalysis — [Subject line] — [Date/Time]

Emails skipped:
• SemiAnalysis — [reason: out of window / no relevant content / etc.]

Unresolved mappings (no research.id / unverified field key):
• [Ticker or company] — [reason]

Stored-evidence check: [window, rows read, tickers checked]
📤 Supabase load: [per the filter's Auto-load policy, step D]

Staging file: [path to datapoints.json]

Token usage: ~[X]k input / ~[X]k output
```

---

## Step 4 — Publish to Notion

After all sections are complete, publish to Notion:

- **Parent page:** Anthropic Output — `33ba883333de80a6ab40d2ed18985f31`
- Use `notion-create-pages` to create a new child page.
- **Page title:** `SemiAnalysis Digest — YYYY-MM-DD` (today's date). Keep the timestamp out of the title.
- Page body: Themes, then one toggle per email (newest first) with nested section sub-toggles, then the
  Processing Summary toggle — per the layout in Step 3. Nest sub-toggles with tab indentation per the Global
  Formatting rule.

**Notion formatting rules:**
- Data point header line: `**[TICKER]** | [field_key] | [confidence] | [impact dot] | SB #[id] or Held: [reason]`; evidence in a blockquote
  `> [evidence_text]`.
- Source line immediately after each evidence blockquote: `📌 Primary: <primary_source> | Secondary: <secondary_source>`.
- **Show the JSON entry under every datapoint (Bobby, 2026-10-20)** — the complete staged row, exactly as in
  `datapoints.json`, in a nested `JSON` sub-toggle. Render it as **wrapped plain text** (one `"key": value` per line,
  inside `{ }`), NOT a code block — Notion code blocks don't wrap and become unreadable single lines.
- Also save `datapoints.json` (identical rows) and note its path in the Processing Summary.
- Themes section: theme title as H3; **What's changing / Beneficiaries / Losers** as bold inline labels with
  bulleted names beneath.
- Section headers as H2 or H3.
- **Footer (required):** add a timestamp footer line at the very bottom of the output: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.
  Footer placement only — never put the timestamp in the title.

---

## Step 5 — Load to Supabase (automatic)

Follow the filter's **Auto-load policy** (steps B–D) once the page is published: gate each row in `datapoints.json`,
insert the qualifying ones, read them back, then update the page with `SB #id` / `Held: reason` and the 📤 Supabase
load block. Skip this step only if Bobby says "stage only", "dry run" or "don't upload" for this run.

---

## Quality checklist (run mentally before publishing)

- [ ] Datapoint Filter skill read; feedback page toggles read by title (Global, SemiAnalysis, extraction standard, callouts, Rules A–D)
- [ ] SemiAnalysis folder swept via folder ID over the 7-day window (or Bobby's specified window)
- [ ] All dashboards / webinars / API & product notices skipped; model intros with exec summaries kept
- [ ] THEMES leads; 2–5 themes; each has What's changing / Beneficiaries / Losers and names its source email(s)
- [ ] One toggle per qualifying email; each email's datapoints/pitches/stories/flags sit only inside its toggle
- [ ] Every qualifying datapoint captured on any company (no universe filter) — not just Theme names
- [ ] Companies without a research.id staged and listed under Unresolved mappings
- [ ] Impact quantified to a model line where possible; hard numbers only when SemiAnalysis supplies them — none fabricated
- [ ] No stock pitches in Section 1 (they go in Section 2)
- [ ] Every row has one resolved primary origin + the delivering secondary; `datapoints.json` follows the Supabase reference
- [ ] SemiAnalysis's own work is `source_type: "independent_research"`; relayed origins follow the origin — never `email` or `semianalysis`
- [ ] Stored-evidence check ran before admission; load gate applied; loaded rows read back
- [ ] Every datapoint shows `SB #id` or `Held: reason`; chat reply ends with the `Supabase: N loaded …` line
- [ ] Unresolved `research_id` / field-key mappings listed, not invented
- [ ] Notion page uses plain markdown, not JSON code blocks
- [ ] Timestamp footer present at bottom with token tally (est.); not in the title
- [ ] Processing summary states total emails in window and reviewed + skipped = total (count from the folder listing, not memory)
- [ ] Every row matches the Datapoint Filter entry contract (schema `field_key`, 3-value `field_impact`, `secondary_source` never empty)
- [ ] Filter version recorded in the Processing Summary
- [ ] Staged rows contain only Supabase columns (+ ticker/company only when research_id is null)
- [ ] Each datapoint on the page shows its JSON entry as wrapped plain text
- [ ] SemiAnalysis forecasts and cost-of-capital rows kept, not cut as "static model levels" or "microstructure"

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
