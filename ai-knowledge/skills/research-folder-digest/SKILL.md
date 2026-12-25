---
name: "research-folder-digest"
description: "Research folder digest for Bobby Ashkenazi (SRS Investment Management). Reads every email in the Research Outlook subfolder over the last 24 hours (or a window/date Bobby gives), runs each candidate datapoint through Bobby's Datapoint Filter, auto-loads qualifying rows to Supabase, and publishes a Notion page under Anthropic Output with three sections: Callouts (most positive, most negative, inflections), Key Themes (what is changing, who benefits, who loses, quantified where possible), and Datapoints (filtered entries with Supabase-ready JSON). Runs end to end in one turn. Always use this skill when Bobby says \"run the research digest\", \"research folder digest\", \"run research\", \"digest my research folder\", \"what came in from BlueFin / Cleveland / Edgewater\", or asks to summarize or extract datapoints from his Research inbox folder, even with a different lookback window. Do not use it for the Tech Specialist or SemiAnalysis folders."
---

# Research Folder Digest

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

Bobby looks for **what is changing in the world, who benefits, and who loses**, ideally quantified, and then for
proof that a thesis is tracking or broken. This digest serves that: read the Research folder, keep only datapoints
that pass the Datapoint Filter, and surface the changes and themes that matter.

Run end to end in a single turn. Do not stop to ask Bobby to "continue".

---

## Step 0 — Load references (once per run)

1. **Datapoint Filter (required).** Read the `datapoint-filter` skill's SKILL.md (listed in available skills, e.g.
   `/mnt/skills/plugins/datapoint-filter/SKILL.md`) and its `references/entry-contract.md` before extracting
   anything. It is the admission test, compression standard and nine-field entry contract for this skill, and its
   Step 0 loads the Notion skill master and the "Datapoint Filter" calibration toggle. If the skill cannot be found,
   stop and tell Bobby; never filter from memory or an old copy. Record the filter version in the Inputs section.
2. **OpenClaw Agent Feedback page** (`33aa883333de817c853ef25feefea41d`): fetch it once with
   `mcp__Notion__notion-fetch`; the filter reuses this copy. Save it and grep for this skill's own toggles:
   - Global Feedback: "Bobby's Investment Philosophy", "Formatting", "Readability", "Sourcing"
   - "Research Folder Digest Feedback" and "Emailed Research Agent" (skill-specific rules from Bobby)
3. **Precedence (same in every extraction skill):** Bobby in this conversation > this file's **Named overrides**
   (listed and dated below) > the Datapoint Filter (its Notion master, then the installed copy). This skill's feedback
   toggles govern retrieval, layout and formatting; they do not change admission, the entry contract or the auto-load
   gate. If one would, report the conflict in the Inputs section and follow the filter until Bobby makes it a named
   override.

**Named overrides:** none. Folder-specific sourcing and `source_type` values below are this skill's own fields, as
the filter allows.

If the Notion fetch fails, continue with the installed filter skill and say so in the Inputs section.

---

## Step 1 — Retrieve emails from the Research folder

Use the **Research** subfolder only, never Inbox, Tech Specialist or Deleted Items. Read by folder ID; sender and
domain searches often return zero results even when emails exist.

- Research folder ID:
  `AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQB-DsGDSHvhSIf7qwd1XBfUAAPlPT-HAAA=`
- Load the tool with `tool_search` ("outlook read resource"), then call `mcp__Microsoft_365__read_resource` on
  `mail:///folders/[folder-ID]` to list messages, and on `mail:///messages/[message-ID]` for each full body.
- If the ID fails, call `mail:///folders/` to find the Research folder's current ID, use it, and flag the change.

**Window:** last 24 hours by default. On a Monday, default to since Friday 00:00 local so the weekend is covered.
Use Bobby's window or date when he gives one.

**Scope:** read every email in the folder within the window, whoever sent it. Bobby adds senders over time, so do
not restrict to a sender list. Name any unfamiliar sender in the Inputs section.

**Fallback only if the folder read fails** (error, or zero messages when emails are expected): search
`mcp__Microsoft_365__outlook_email_search` by the known sender addresses below over the same window, and state in
the Inputs section that the fallback was used and may miss newer senders.

| Analyst | Firm | Email |
|---|---|---|
| Warren Forman | BlueFin Research | wforman@bluefinresearch.com |
| Chandler Converse | Cleveland Research | cconverse@cleveland-research.com |
| Kevin Rottinghaus | Edgewater Research | kevin@edgewaterrc.com |

Skip survey invites, event logistics and admin emails after a quick body scan, and list them as skipped.

---

## Step 2 — Extract and filter

For each email, pull candidate datapoints. Then run the filter's **stored-evidence check** (Auto-load policy, step A)
once for all tickers in the run, and apply the admission test (relevance, consequence, evidence, increment) with the
stored rows in view, so a datapoint already in Supabase fails the increment test here rather than at upload. Keep or
Remove only; zero kept from an email is a valid result.

Folder-specific points (the consensus test, ratings/PTs and the same-checks rule for Cleveland "Juice" emails now
live in the Datapoint Filter):
- **Sourcing.** `primary_source` is the underlying origin the analyst cites (channel checks, a named supplier
  contact, IDC, a company disclosure). If none is cited, use the analyst's own work, e.g. "Cleveland Research
  channel checks". `secondary_source` is the email itself: "Analyst Name (Firm) email, YYYY-MM-DD, subject".
- **Duplicates across emails.** Stage once under the earliest email; later emails point back in one line.
- **Company mapping.** Use the Companies database view
  (https://app.notion.com/p/ca84b2db389a4ce388c8644c3002d65e?v=2bcc8b74ef8f4aa59c115e760d311038) for ticker,
  company name and sector. Datapoints on companies outside it are still kept if they pass the filter.

---

## Step 3 — Build the digest

### Section 1 — Callouts

Lead the page. Fixed caps, honest fill; never pad. Skip an empty sub-section.
- 🎯 **Biggest datapoint** (1): if Bobby reads nothing else, this.
- 🟢 **Most positive** (up to 5)
- 🔴 **Most negative** (up to 5)
- 🔄 **Inflections** (up to 5): acceleration or deceleration vs the prior read, pricing regime changes,
  first-time disclosures, guide direction changes, supply/demand language appearing or flipping.

Each line: impact dot, **ticker**, the change with **numbers bolded**, then `YYYY-MM-DD | Source`. Telegraph style.
Every callout must trace to a kept datapoint in Section 3.

### Section 2 — Key Themes

The cross-email view of what is changing. Usually 2–5 themes; one strong theme beats five thin ones. For each:
- **What is changing:** the shift, with the numbers that show it.
- **Who benefits / who loses:** named companies, the mechanism, and the size of the effect where the evidence
  supports it (units, $, %, share). Say plainly when the effect cannot be quantified yet.
- **Evidence:** the datapoints behind it, by ticker and source.
- **What would prove it wrong:** the counter-evidence or next datapoint to watch.

Do not invent quantification. A theme built from one relayed claim is a datapoint, not a theme.

### Section 3 — Datapoints

Kept entries only, grouped in alphabetical per-ticker toggles. For each entry:
- Header line: impact dot + **TICKER** | Category | confidence | `SB #id` once loaded, or `Held: reason`
- `Date: YYYY-MM-DD | Source: [primary] via [secondary] | ` then the evidence text, numbers bolded
- **What changed** and **Why it matters**, one line each
- The JSON entry as wrapped plain text (not a code block; code blocks render as one unreadable line)

Each row follows the Datapoint Filter's entry contract exactly (nine fields; `field_key` schema keys;
`field_impact` positive / negative / mixed; `secondary_source` never an empty string). This folder's `source_type`:
`independent_research` for independent research firms (BlueFin, Cleveland, Edgewater); `sell_side` for bank research.
Impact dots are display-only, per the filter.

### Section 4 — Inputs and processing summary

- Total emails in the window; every email reviewed (sender, firm, subject, received time) and every email skipped
  with the reason. Reviewed + skipped must equal the total.
- Datapoints kept vs removed per email (counts only, no rejected detail unless Bobby asks for an audit).
- Stored-evidence check scope (window, rows read, unresolved tickers).
- 📤 Supabase load block, per the filter's Auto-load policy step D.
- References read, any that failed, and any rule conflicts noted in Step 0.

---

## Step 4 — Publish to Notion

- Parent: **Anthropic Output** (`33ba883333de80a6ab40d2ed18985f31`). Tool: `mcp__Notion__notion-create-pages`.
- Title: `Research Digest — YYYY-MM-DD` (run date; add the window if not the default, e.g. `(2026-10-16 → 10-19)`).
- Notion markdown, confirmed in the 2026-10-20 test run:
  - Each section is a native toggle heading: `<toggle heading="h2">` with the title on the next line and children
    after a blank line, closed by `</toggle>`. Sub-toggles (per ticker, per entry, per theme) are plain `<toggle>`
    blocks nested inside. Do not use `<details>`/`<summary>`; Notion now saves them as literal text, even though
    the older Formatting toggle on the feedback page still describes them.
  - Never start a toggle title with "1." or "2."; Notion reads it as a numbered list and leaves the title empty.
    Start section titles with an emoji instead (📢 Callouts, 🧵 Key Themes, 📊 Datapoints, 📥 Inputs).
  - Escape every dollar sign as `\$`; a bare `$...$` pair renders as inline math.
- **Checkpoint:** once Section 3 is drafted, publish the page, then add Sections 1, 2 and 4 with
  `mcp__Notion__notion-update-page`. A draft page always exists even if the run is cut short.
- Bold section headers, dates and every model-moving figure. Dates are YYYY-MM-DD everywhere.

---

## Step 5 — Load to Supabase (automatic)

Follow the filter's **Auto-load policy** (steps B–D) once the page is published: gate each kept row, insert the
qualifying ones, read them back, then update the page with `SB #id` / `Held: reason` and the 📤 Supabase load block.
Skip this step only if Bobby says "stage only", "dry run" or "don't upload" for this run.

---

## Final check

- [ ] Every kept datapoint passes all four admission tests; "what should Bobby think differently?" is answerable
- [ ] Every callout and theme traces to a kept datapoint
- [ ] Themes say who benefits and who loses, with mechanism; quantified only where evidence supports it
- [ ] Every row matches the Datapoint Filter entry contract; `primary_source` is never the email sender
- [ ] Filter version recorded in the Inputs section
- [ ] Impact dot on every callout and datapoint; numbers bolded
- [ ] Reviewed + skipped = total emails in the window
- [ ] Stored-evidence check ran before admission; its scope is in Inputs
- [ ] Load gate applied; loaded rows read back; page shows `SB #id` or `Held: reason` on every datapoint
- [ ] Chat reply ends with the `Supabase: N loaded …` line, then the token line

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
