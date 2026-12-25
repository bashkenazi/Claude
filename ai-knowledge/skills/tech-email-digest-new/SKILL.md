---
name: "tech-email-digest-new"
description: Tech Specialist folder digest for Bobby Ashkenazi (SRS Investment Management). Reads emails in the "Tech Specialist" Outlook subfolder over the last 24 hours (or a window/date Bobby specifies), extracts datapoints that change a company's growth profile, margin profile, competitive positioning, or shareholder return, tags each with its primary and secondary source, organizes them by sector using Bobby's Notion universe, publishes a digest page under Anthropic Output in Notion, and auto-loads qualifying rows to Supabase. Runs end to end in a single turn (no "continue" step), checkpoint-publishing the page partway so a draft always exists. Use this skill whenever Bobby says "run tech specialist digest", "run the tech specialist digest", "tech specialist digest", "run TS digest", "run email digest", "digest the tech specialist folder", or "summarize my tech specialist emails", even if he gives a different lookback window or a specific date.
---

# Tech Specialist Digest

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

## Fixed references
- **Universe (the ONLY universe source):** https://app.notion.com/p/ca84b2db389a4ce388c8644c3002d65e?v=2bcc8b74ef8f4aa59c115e760d311038
  Its data source is `collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87` (columns: Company, Ticker, Sector, Tier). Do not use any other company list, page, or memory file for sector mapping.
- **Output parent page (Anthropic Output):** page ID `33ba883333de80a6ab40d2ed18985f31`
- **Source folder:** Outlook > Inbox > "Tech Specialist"
- **Scratch directory:** `/tmp/ts_digest/` (`notes.md`, `state.md`, `universe.md`)
- **Datapoint Filter (required):** the `datapoint-filter` skill (listed in available skills, e.g.
  `/mnt/skills/plugins/datapoint-filter/SKILL.md`) and its `references/entry-contract.md`. It is the admission test,
  compression standard, nine-field entry contract and auto-load gate for every datapoint, and its Step 0 fetches the
  OpenClaw Agent Feedback page (`33aa883333de817c853ef25feefea41d`) once for the skill master and calibration
  toggles. If the skill cannot be found, stop and tell Bobby; never filter from memory.
- **Supabase:** `mcp__Supabase__execute_sql` (tool_search "supabase execute sql"), destination per the filter's
  Auto-load policy.

**Precedence (same in every extraction skill):** Bobby in this conversation > this file's **Named overrides**
(listed and dated below) > the Datapoint Filter (its Notion master, then the installed copy). This skill's feedback
toggles govern retrieval, layout and formatting; they do not change admission, the entry contract or the auto-load
gate. If one would, report the conflict in the Inputs section and follow the filter until Bobby makes it a named
override.

**Named overrides:**
- **Universe scope** (Step 4): out-of-universe names are kept only with a clear read-through to a universe name, and
  the row goes on that universe name.

## Tools (exact names — load them in one go, do not explore)

All are deferred. Load with `tool_search` using these queries, then call by exact name:

| Purpose | Exact tool name | tool_search query that loads it |
|---|---|---|
| List folder emails | `mcp__Microsoft_365__outlook_email_search` | search Outlook mail by folder date sender |
| Read an email | `mcp__Microsoft_365__read_resource` | outlook_email_search read_resource |
| Read universe schema | `mcp__Notion__notion-fetch` | notion query data sources |
| Query universe rows | `mcp__Notion__notion-query-multiple-data-sources` | (loaded with the query above) |
| Publish page | `mcp__Notion__notion-create-pages` | Creates one or more Notion pages with the specified properties and content |
| Update page (checkpoint → final) | `mcp__Notion__notion-update-page` | notion update page |

Notes:
- The single-source `notion-query-data-sources` tool may not load. Use `notion-query-multiple-data-sources` instead. It requires ≥2 URLs, so pass the universe collection plus its linked `collection://350a8833-33de-8078-a0fe-000b4ca83e10` and query only the universe table.
- Universe query (one call, grouped): `SELECT "Sector", group_concat("Ticker", ', ') AS t FROM "collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87" GROUP BY "Sector"`. Save the result to `/tmp/ts_digest/universe.md` and reuse it for the rest of the run. Do not re-query.

## Single-pass run with checkpoint publish (mandatory)

Run the whole digest in one turn. Never stop to ask Bobby to "continue". `read_resource` returns raw HTML inline, so context is protected by writing notes to disk after every email and by publishing a checkpoint page partway through.

1. Set the window (Step 1). Write it to `state.md`.
2. Load the tools listed above in one go. Read the Datapoint Filter skill and its `references/entry-contract.md`, and run its Step 0 (one feedback-page fetch).
3. Load the universe → `universe.md`.
4. Pull the email list (Step 3). Triage all emails (Step 3a). Write the full list to `state.md` with a status for each: `noise`, `duplicate`, `to-read`, `done`.
5. Read `to-read` emails newest first (Step 3b). After each one, append its datapoints to `notes.md`, each with its staged row (Step 5), and mark it `done` in `state.md`. Do not carry email content forward in your reasoning once it is in `notes.md`; work from the notes file.
6. **Checkpoint publish.** After the 9th email is `done` (only if more `to-read` emails remain), run the stored-evidence check (Step 4a) for the tickers in `notes.md` so far, then build the page from `notes.md` + `universe.md` (Steps 4–6) and publish it (Step 7). Put `Status: In progress — X of Y emails read` at the top of the header. Record the page ID/URL in `state.md`. Then keep reading. Do not reply in chat or pause here.
7. Read every remaining `to-read` email, appending to `notes.md` as before.
8. **Final publish.** Run the stored-evidence check (Step 4a) for tickers not yet checked. Rebuild the full page from `notes.md` and replace the checkpoint page's content with `mcp__Notion__notion-update-page` (replace the whole content, do not append, so sector headers are not duplicated). Remove the "In progress" status line. If there was no checkpoint (≤9 `to-read` emails), create the page once with `mcp__Notion__notion-create-pages`.
9. **Load to Supabase** (Step 8), then update the page with `SB #id` / `Held: reason`.
10. Reply in chat once, at the end (Step 7).

If the run is cut off after the checkpoint, the checkpoint page already exists and its header shows how many emails were read. On the next run for the same window, if `state.md` exists, read only emails not marked `done` and update the same page.

## Step 1: Set the window
Default lookback is the trailing 24 hours from now. If Bobby names a date ("for 10/14"), use that full calendar day in ET (00:00–23:59 ET, converted to UTC). If he names a window ("last 3 days", "since Friday"), use that instead. State the window at the top of the output.

## Step 2: Universe mapping
Use only the universe database above. Use the sectors exactly as named in the database. Universe names with a blank Sector go in an "Unassigned" section at the end, and the header lists them so the database can be fixed. If a company in an email is not in the universe, apply the out-of-universe rule below.

## Step 3: Pull the emails
Call `mcp__Microsoft_365__outlook_email_search` with `folderName: "Tech Specialist"`, `afterDateTime` and `beforeDateTime` (UTC), `limit: 25`, and no query. Page with `offset` until all results are returned.

### Step 3a: Triage (from subject + preview only)
Mark as `noise` and do not open:
- Event invites, call reminders, call reschedules, replay links, conference/bus-tour/roadshow notices
- Survey requests ("please share your inputs", "participation requested")
- Buyside bogey survey results (JPM, Barclays, etc.) — these belong to the earnings-preview skill, not this digest
- Trade ideas and derivatives pitches with no company data
- Desk flow-only notes (e.g., Jefferies Favuzza evening "A Few Charts" notes) — keep his morning note

Exact duplicates (same subject + sender) → mark the extra copy `duplicate`.

Everything else is `to-read`. Do not cap or skip Substack/TMTB emails (Morning Wrap, EOD Wrap, OCP/event highlights, Podcast Intel) — read them in full.

### Step 3b: Reading rules (limit context per email)
- When reading a body, extract only content dated inside the window. Ignore forwarded prior-day editions below a "From:/Sent:" line (e.g., UBS Asia Tech Headlines carrying prior days, Jefferies forwards of old quarterly notes).
- Ignore event calendars, conference schedules, NDR tables, analyst-marketing lists, disclaimers, and "upcoming calls" sections.
- If a read result is saved to a file instead of returned inline, strip the HTML with a script and read only the relevant chunks.
- Write each email's datapoints to `notes.md` immediately after reading it, before opening the next.

The header reports: emails found, fully processed, cut as noise (with subjects), duplicates, and unread (if any).

## Step 4: Extract datapoints
Apply the Datapoint Filter to every candidate: Keep only what passes its admission test, word it to its compression
standard, and follow its consolidation rules (relays are not corroboration; one event is one event). The lists below
are this folder's priorities and folder-specific cuts; where they conflict with the filter, the filter governs.

**Priorities (still must pass the filter):**
- Quantified channel checks and supply-chain data: orders, lead times, pricing, utilization, inventory, shipments, wafer starts.
- Capex, capacity, and hyperscaler spend data.
- LTAs, prepayments, deposits, reservation fees, backlog, and RPO commentary — flag these prominently.
- Management or IR commentary from meetings, NDRs, and conferences that is new versus the last print.
- Estimate changes, but only with the driver behind them.
- Share shifts, design wins and losses, qualification news, and M&A.
- Buybacks, dividends, and capital-return changes.

**Folder-specific cuts** (in addition to the filter's exclusions, which already cover ratings/PTs, consensus and
earnings recaps, and pure opinion):
- Event invites, marketing, scheduling, auto-replies.
- Macro commentary with no company or sector read-through.

**Out-of-universe names:** Keep only with a clear read-through to a universe name. Place under that name's sector and state the read-through ("read-through for MU").

**Duplicates:** Write a repeated datapoint once and list every secondary source on the page. The staged row takes the
email that states it most fully as `secondary_source` (one per row). If sources conflict on a number, show both and
attribute each; stage one row per independent origin.

**Inference:** If a figure is implied rather than stated, prefix the bullet with "(Inferred)" and say so in
`evidence_text`. Inferred rows are held at load.

### Step 4a: Stored-evidence check
Run the filter's Auto-load policy step A (resolve `research_id` from `research_directory`, pull recent stored rows)
for the tickers in `notes.md`, at the checkpoint and before the final publish. Mark any datapoint that restates a
stored event as Remove (duplicate of SB #id) in `notes.md`; keep revisions and independent confirmations and name the
stored ID they update.

## Step 5: Source every bullet

`— Primary: <origin of the datapoint> | Secondary: <sender firm (analyst)>, <email date>`

- **Primary** is where the information originated (company management at a named event, channel check, distributor, customer, expert call, filing, named press outlet). If none is given beyond the analyst, write "Primary: <firm> analyst view".
- **Secondary** is the email sender: firm and person.

**Staged row (every kept datapoint).** Follow the filter's entry contract exactly: nine fields, `field_key` schema
keys, `field_impact` positive / negative / mixed, `ticker` + `company` beside the row only when `research_id` is null.
This folder's values:
- `primary_source` / `secondary_source`: as above; `secondary_source` = "Analyst Name (Firm) email, YYYY-MM-DD, subject".
- `source_type`, by origin: `sell_side` for broker work and desk channel checks, `company` for management or IR
  commentary and filings, `news` for a named press outlet, `substack` for Substack newsletters (e.g. TMTB),
  `independent_research` for independent research firms. Never `email` because email delivered it.
- `event_date`: the date the origin first published it; if only the email date is known, use it as the labeled
  fallback.
- `evidence_text`: the filter's compression standard (full numbers, baseline and caveats). The page bullet can be
  shorter and fragment-style; the row keeps the detail.

## Step 6: Write the output

**Page title:** `Tech Specialist Digest — YYYY-MM-DD` (the date the window covers).

**Header:** window, emails found / processed / noise (with subjects) / duplicates / unread, Unassigned universe names, the Datapoint Filter version applied, and one line `Supabase: N loaded (IDs a–b) · H held · D duplicates skipped`.

**1. Call-outs.** The 5–10 most important datapoints, most model-moving first.

**2. Data points by sector.** One section per universe sector, in universe order, only sectors with datapoints. Group bullets by company under each sector. After load, end each bullet with `SB #id` or `Held: reason`.

**3. 📥 Staged rows.** Alphabetical per-ticker toggles, each holding that ticker's rows as wrapped plain-text JSON (one `"key": value` per line, not a code block).

**4. 📥 Inputs.** Stored-evidence check scope and the 📤 Supabase load block (filter Auto-load policy, step D).

**Format rules:**
- Concise, one line per datapoint where possible.
- Bold the important points and figures.
- Sentiment marker at the start of every bullet, per the filter's display convention: 🟢🟢 broad/structural positive, 🟢 positive, 🔵 mixed, 🔴 negative, 🔴🔴 broad/structural negative.
- Use tickers, not company names.
- Footer only (never in the title): `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.

## Step 7: Publish
Create the page with `mcp__Notion__notion-create-pages`, parent `{"type":"page_id","page_id":"33ba883333de80a6ab40d2ed18985f31"}`, `allow_async: false`. If the content is too large for one call, create the page with the header + Call-outs, then add the sector sections with `mcp__Notion__notion-update-page`. For the final publish after a checkpoint, replace the existing page's full content rather than creating a second page.

Reply in chat once, after the final publish and the load, with the Call-outs section, a link to the page and the `Supabase: N loaded …` line.

If the folder has no qualifying emails in the window, do not create a page. Say so in chat.

## Step 8: Load to Supabase (automatic)
Follow the filter's **Auto-load policy** (steps B–D) after the final publish: gate each kept row, insert the
qualifying ones, read them back, then update the page with `SB #id` / `Held: reason` and the load summary. Skip this
step only if Bobby says "stage only", "dry run" or "don't upload" for this run.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
