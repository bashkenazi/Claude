---
name: "alphasense-digest"
description: "AlphaSense sell-side digest for Bobby Ashkenazi (SRS Investment Management). Pulls the last 24 hours of AlphaSense broker research for Tier 1-2 companies in Bobby's Companies DB (two most substantive notes per ticker), extracts text via batched GenSearch, runs every candidate through the Datapoint Filter as a hard gate, publishes a Notion page under Anthropic Output with Callouts, Key Themes (what is changing, who benefits, who loses) and Datapoints, then auto-loads rows to Supabase. Always use this skill when Bobby says \"run the alphasense digest\", \"alphasense digest\", \"run alphasense\", \"run AS digest\", \"what's new on AlphaSense\", \"digest today's broker research\", \"run AS digest semis/hardware/software/internet-power\", or asks for datapoints from the last day of AlphaSense broker research across his coverage, even with a different window or tier. Not for a single question about one company (use alphasense) or for Outlook folders (use research-folder-digest, tech-email-digest-new or semianalysis-digest)."
---

# AlphaSense Digest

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

Bobby looks for **what is changing in the world, who benefits, and who loses**, ideally quantified, and for proof
that a thesis is tracking or broken. This digest pulls the day's AlphaSense sell-side research on his Tier 1-2
names, keeps only datapoints that pass the Datapoint Filter, and surfaces the changes and themes that matter.

**Speed rules.** The run must scale to hundreds of notes, so:
- Never open AlphaSense document links, web pages, HTML, PDFs, images or charts. Content comes only from
  `alphasense_doc_search` metadata and `alphasense_genai` answer text.
- Large tool results (Notion reference page, GenSearch answers) land in files under `/mnt/user-data/tool_results/`.
  Parse them with a short Python script and read only the parts needed; never `grep` or `cat` a whole result
  (they are single-line JSON and print in full).

---

## Step 0 — Load references and arm the filter gate

1. **Datapoint Filter (mandatory).** Read the `datapoint-filter` skill's SKILL.md and `references/entry-contract.md`.
   If the skill is missing, stop and tell Bobby.
2. **AlphaSense skill.** Read the `alphasense` skill's SKILL.md. Load `alphasense_check`, `alphasense_doc_search`
   and `alphasense_genai` via `tool_search`. If unavailable, tell Bobby to connect SRS MCP in Customize and stop.
3. **OpenClaw Agent Feedback page** (`33aa883333de817c853ef25feefea41d`), one `mcp__Notion__notion-fetch`. Extract
   with Python only these toggles: "🧩 SKILL: datapoint-filter — master text", the "Datapoint Filter" calibration
   toggle, Global Feedback ("Bobby's Investment Philosophy", "Formatting", "Readability", "Sourcing"),
   "Evidence_text compression rules", and "AlphaSense Digest Feedback" (may not exist yet).
4. **Precedence (same in every extraction skill):** Bobby in this conversation > this file's **Named overrides**
   (listed and dated below) > the Datapoint Filter (its Notion master, then the installed copy). This skill's feedback
   toggles govern retrieval, layout and formatting; they do not change admission, the entry contract or the auto-load
   gate. If one would, report the conflict in the Inputs section and follow the filter until Bobby makes it a named
   override.

   **Named overrides (Bobby's direct instructions for this skill):**
   - **Sourcing** (Step 3b): broker's own work names the firm only as `primary_source`.
   - **evidence_text ≤150 characters** (Step 3b), overriding the filter's 25–50-word guide. The filter's
     no-information-loss rule still applies: if a fact cannot be stated in 150 characters without losing a
     material number, baseline or caveat, split it into two rows rather than drop the detail.
5. **Arm the gate.** Record filter version and an empty candidate ledger for the Step 3c check.

---

## Step 1 — Company list (one sector group per run)

A full Tier 1-2 day does not fit in one chat, so each run covers **one sector group**. Bobby names it ("run AS
digest semis"); with no group named, ask which one in one short question. Groups (Companies DB `Sector` values):
- **semis**: Semis A-M, Semis N-Z, AI / GPU / Compute
- **hardware**: Hardware A-M, Hardware N-Z, MLCCs
- **software**: Software A-L, Software M-Z, Software A-M, Software N-Z, Services
- **internet-power**: Internet, Power, Other Sectors, and rows with no sector

Query the Companies DB (`collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87`) via
`mcp__Notion__notion-query-multiple-data-sources` (pass a second collection URL to satisfy the two-source minimum)
for Ticker, Company, Sector, Tier in that group. Default **Tier ≤ 2**; use Bobby's tier when given.

## Step 2 — Find documents (free)

**Window:** last 24 hours, `America/New_York`; on a Monday, since Friday 00:00 ET. Use Bobby's window when given.

1. **Earnings-feed reuse (free).** Query Snowflake for recent stored GenSearch answers on covered tickers:
   `SELECT ticker, phase, markdown FROM SRS_MCP.EARNINGS_FEED.ALPHASENSE_GENSEARCH_RAW WHERE asked_at >= <window
   start> AND status='done'`. Use a `reaction` row as extraction text for that ticker (skip its GenSearch). Ignore
   `preview` rows unless they contain non-consensus evidence; consensus previews fail the filter.
2. **Per-company searches (default).** Resolve each company to its AlphaSense ID once with
   `alphasense_check(action="company", ticker=...)` (free) and cache it on the Notion page "AlphaSense Company ID
   Map" under Anthropic Output; skip unresolved names and list them. Then call
   `alphasense_doc_search(company_id=..., document_types=["broker_research"], primary_only=true, date_from/date_to,
   timezone="America/New_York", max_documents=25)`. Results are small and only about that company.
   Do **not** use keyword search for company lists: common-word names (Oracle, Cadence, Intuit, F5, Apple) return
   hundreds of false hits, and every result lands in the conversation.
3. **Sector notes.** Also run one keyword search for the group's industry notes (e.g. `"memory" AND (DRAM OR
   NAND OR HBM)`, `"semiconductor equipment" OR WFE`) with `max_documents=50`, and keep only notes whose title is an
   industry or multi-company piece.
4. **Two notes per ticker.** For each ticker pick the two most substantive notes: single-company or industry
   deep dives first; skip morning compilations, daily wraps, event invites, rating- or PT-only notes, earnings
   calendars and consensus-only previews. A note tagged to several tickers counts for each.
5. Log searches, documents found, kept and skipped (with reasons) for the Inputs section.

If nothing remains, publish a short page saying so (with Inputs) and stop.

---

## Step 3 — Extract with GenSearch (paid), then filter

### 3a. Batch and prompt

One `alphasense_genai(action="ask")` per run, **≤40 document IDs** per call (split if more); leave `mode` unset. Prompt verbatim:

> For each document, give only the 3 to 5 most important NEW datapoints about a company's demand, pricing, units,
> share, costs, margins, capacity, lead times, backlog, customer wins or losses, capital allocation or financing.
> One line each: company and ticker, the fact with numbers, period and comparison baseline, the cited origin of
> the evidence (company, channel checks, a named third party such as TrendForce, or the analyst's own estimate),
> and whether it is an actual, a forecast or an inference. Do not list model tables, quarterly or annual estimate
> series, consensus recaps, ratings, price targets or valuation. Do not describe charts. Sector: [sector].
> Window: [date_from] to [date_to].

**Slow answers.** Never resubmit an ask. If it returns `running` and an answer pane is showing, record the
conversation ID, tell Bobby the digest resumes when he says "continue", and end the turn. On resume (or on a
client without the pane) call `alphasense_check(action="status", conversation_id=...)` once per pending call; the
result lands in a file — parse `markdown` with Python.

### 3b. Filter every candidate

Split each answer into candidates and keep each one's AlphaSense citation link. Run the filter's **stored-evidence
check** (Auto-load policy, step A) once for all tickers in the run, then apply the admission test with the stored
rows in view, and record **Keep** or **Remove** per candidate. Remove: earnings or consensus recaps, model levels without a
consensus comparison or mechanism, scenario arithmetic, old baselines already disclosed, product specs without
commercial consequence, read-throughs without numbers.

**Sourcing (Bobby's rule):**
- `primary_source` = the origin, named briefly. If the broker's own work: the firm only ("Bernstein",
  "J.P. Morgan"). If the broker cites an origin: that origin ("TrendForce", "SpaceX management", "Reuters",
  "Korea customs data").
- `secondary_source` = `null` when the broker is primary (never `""`; the contract forbids empty strings); the
  firm name only when it relayed another origin (primary "TrendForce", secondary "Bernstein").
- One origin per row; split rows rather than mix origins.
- `source_type` follows the origin: `sell_side` for broker work, `company` for company disclosures, `news` for
  press, per the entry contract.
- The AlphaSense link goes on the display line, never in the JSON.

**evidence_text: ≤150 characters.** Number-first, one fact cluster, ending with the class in brackets
("(forecast)", "(management)", "(channel checks)", "(announcement)"). Cut supporting detail; it belongs in
"What changed / Why it matters", not the JSON.

### 3c. Gate check (must pass before Step 4)

- Filter skill and contract were read this run (version recorded).
- Every candidate has a verdict; candidates = kept + removed.
- Stored-evidence check ran and its scope is recorded.
- Every kept entry: nine contract fields, valid enums, `evidence_text` ≤150 characters, sourcing per 3b
  (`secondary_source` null, not `""`, when the broker is primary), plus `ticker`/`company` beside it when
  `research_id` is null.
If any check fails, fix and re-check the failing items; never publish around the gate.

---

## Step 4 — Build the digest

### 📢 Callouts (leads the page)

Caps, honest fill, skip empty sub-sections: 🟢 Most positive (≤5) · 🔴 Most negative (≤5) · ↗️ Positive
inflections (≤5) · ↘️ Negative inflections (≤5) · 📈 Biggest positive changes (≤3) · 📉 Biggest negative changes (≤3).
Line: impact dot, **ticker**, the change with **numbers bolded**, `| YYYY-MM-DD | Source`. Each traces to a kept
entry. An item appears in only one sub-section unless it is the single largest item in both.

### 🧵 Key Themes

2–4 themes. Each is a toggle whose **title is the theme stated as a bold one-line thesis** (readable without
opening), e.g. `<toggle>` then `**Substrates are the next AI bottleneck, and customers are paying to fix it**`.
Inside:
- **What is changing:** the cross-note shift.
- **Who benefits / who loses:** named companies and mechanism; size where evidence supports it, otherwise say so.
- **What would prove it wrong.**

**No repetition with Callouts:** a theme must not restate any fact or number already shown in a Callout. Build
themes from the supporting evidence (industry data, mechanism, second-order effects). If a theme would only
repeat Callouts, drop it. A theme built on one note is a datapoint, not a theme.

### 📊 Datapoints

Kept entries in alphabetical per-ticker toggles (repeats of Callouts are fine). Per entry:
- Header: impact dot + **TICKER (name)** | Category | confidence | `SB #id` once loaded, or `Held: reason`
- `Date | Source | [AlphaSense link]` then the fact, numbers bolded
- **What changed** and **Why it matters**, one line each
- The JSON as plain text (not a code block), per the entry contract and 3b

### 📥 Inputs and processing summary

Window, tiers, searches run, documents found/kept/skipped (with reasons), earnings-feed rows used, GenSearch calls
(sector, doc count, conversation ID, status), filter gate line with kept/removed counts, stored-evidence check
scope, 📤 Supabase load block (filter Auto-load policy, step D), references read, failures and conflicts.

---

## Step 5 — Publish

- Parent **Anthropic Output** (`33ba883333de80a6ab40d2ed18985f31`), `mcp__Notion__notion-create-pages`.
- Title `AlphaSense Digest — YYYY-MM-DD — <group>`. Footer only: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.
- Sections as `<toggle heading="h2">` with an emoji title; sub-toggles plain `<toggle>`; escape `$` as `\$`.
- Bold dates and model-moving figures. Dates YYYY-MM-DD.

## Step 6 — Load to Supabase (automatic)

Follow the filter's **Auto-load policy** (steps B–D) once the page is published: gate each kept row, insert the
qualifying ones, read them back, then update the page with `SB #id` / `Held: reason` and the 📤 Supabase load block.
Skip this step only if Bobby says "stage only", "dry run" or "don't upload" for this run.

## Final check

- [ ] Gate passed and recorded
- [ ] Theme titles are bold one-line theses; no theme repeats a Callout fact or number
- [ ] `evidence_text` ≤150 characters; primary = firm or cited origin; secondary null unless relayed
- [ ] Load gate applied; loaded rows read back; every datapoint shows `SB #id` or `Held: reason`
- [ ] Chat reply ends with the `Supabase: N loaded …` line
- [ ] No AlphaSense links inside JSON; every display line has one
- [ ] No documents, HTML, PDFs or charts opened; no GenSearch ask resubmitted

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
