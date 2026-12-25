---
name: "twitter-digest"
description: "Twitter / X digest for Bobby Ashkenazi (SRS Investment Management). Reads the unprocessed X pages his Grok bot publishes to Notion Anthropic Output (X List Monitor, X Idea Scan, AI Build & Financing Sweep and any other 'X …' run page), runs every candidate through the Datapoint Filter with automatic Supabase load, and writes a run to the Twitter digest section of the 𝕏 Feed tab of his Bobby Tech Daily artifact: Hot Topic, Callouts, What's Changing, Most Talked About (mention leaderboard vs prior runs), Key Themes and Datapoints. Then moves the processed Grok pages to Archived. Use whenever Bobby says \"run twitter\", \"run the twitter digest\", \"twitter digest\", \"run X digest\", \"digest my X pages\", \"what's X saying\", \"what's hot on twitter\", \"process the grok pages\", \"update the twitter tab\", or asks for themes, callouts or datapoints from his X / Grok output, even with a different window. Not for reading X live in the browser, the Feedly digest, or Outlook folders."
---

# Twitter Digest

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads until the final output is delivered. It is an **estimate** (the chat environment exposes no token meter), so always label it "est." and never present it as exact.

- **Tool calls (N):** count every tool call: MCP tools, Notion, Supabase, Artifact, bash, file and skill reads.
- **In:** for every tool result and every file or skill read, add its approximate size in tokens: characters ÷ 4 for prose, characters ÷ 3 for tables, JSON or number-dense output.
- **Out:** add the approximate size of everything written: tool inputs (SQL, JSON, run records) plus chat replies.
- Round to the nearest 1k (use 0.1k under 10k).
- **Report it** in the run record footer and as the last line of the chat reply: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.

X is where a view gets repeated before it shows up in research. Bobby reads this digest for two things: the hard
datapoints worth storing, and the conversation itself, meaning what everyone is suddenly talking about, what changed
since the last run and who benefits or loses. Datapoints go through the Datapoint Filter. The conversation sections
(Hot Topic, Most Talked About, What's Changing) are allowed to cover opinion and chatter, because volume and shifts
in tone are the signal there. Label which is which, and never let chatter leak into the datapoint rows.

Run end to end in a single turn. Do not stop to ask Bobby to "continue".

---

## Fixed references

| What | Value |
|---|---|
| Source pages | Children of **Anthropic Output** `33ba883333de80a6ab40d2ed18985f31` whose title starts with `X ` (e.g. `X List Monitor (YYYY-MM-DD AM)`, `X Idea Scan: Longs & Shorts (YYYY-MM-DD)`) or with `AI Build & Financing Sweep` |
| Archive destination | **Archived** `40da883333de81a28d02ca1fdae930d5` (under Anthropic Output) |
| Output | **Bobby Tech Daily** artifact `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`, **𝕏 Feed** tab (Twitter digest section on top, raw Grok run below), run records in its database collection `twitter_runs` |
| Universe | **Companies DB** `collection://54e1fc28-0c99-43cf-9d42-a6aa7de55d87` (Company / Ticker / Sector / Tier), the only universe source |
| Feedback page | **OpenClaw Agent Feedback** `33aa883333de817c853ef25feefea41d` |
| Datapoint Filter | `datapoint-filter` skill: its SKILL.md and, if present, `references/entry-contract.md` (the contract is also its Appendix) |
| Supabase | project `hftouzahniiwigcchvje`, table `public.research_evidence`, per the filter's Auto-load policy |
| Tab code | `scripts/add_twitter_digest.py` (re-adds the digest section only if it is missing) |
| Run record shape | `references/run-record.md` |

**Tools, loaded in one batch at the start:**
`ToolSearch` with `select:mcp__Notion__notion-fetch,mcp__Notion__notion-search,mcp__Notion__notion-move-pages,mcp__Notion__notion-query-data-sources,mcp__Supabase__execute_sql,ArtifactData`.
`Artifact` (read/publish) is always available.

**Which pages count.** `X List Monitor`, `X Idea Scan` and `AI Build & Financing Sweep` (added by Bobby 2026-11-06) are the core inputs. Any other `X …` run page that carries
posts with links is read too. `X Follow Audit` and `X Follow List` pages are list configuration, not content: skip
them, leave them in place, and list them as skipped. `Universe Datapoint Sweep` pages mix X with filings and have
their own load; they are out of scope.

---

## Step 0 — Load references (once per run)

1. **Datapoint Filter (required).** Read the `datapoint-filter` skill's SKILL.md before extracting anything; its
   Step 0 loads the Notion master and the "Datapoint Filter" calibration toggle. If it cannot be found, stop and tell
   Bobby. Never filter from memory. Record the filter version for the Inputs section.
2. **Feedback page.** Fetch it once with `mcp__Notion__notion-fetch` (the filter reuses this copy). Read the
   "Global Feedback to be read by every agent" toggle and the skill's own toggle, **"Twitter Digest Feedback"**. If
   that toggle does not exist yet, say so in Inputs and carry on. Any rule dated after this SKILL.md overrides it.
3. **Precedence:** Bobby in the current conversation > this skill's Named Overrides (below) > the Datapoint Filter
   (Notion master first, installed copy second). Feedback toggles control retrieval, layout and formatting only.
   They cannot change admission, the entry contract or the load gate; if one would, report the conflict in Inputs and
   the filter wins until Bobby makes it a named override.
4. **Prior runs.** Read the last 7 records of `twitter_runs` with `ArtifactData` (action `list`, collection
   `twitter_runs`, on the Tech Daily URL). The latest one is the baseline for What's Changing and for mention deltas.
   If there are none, this is the first run: say so, and show counts without deltas.

### Named Overrides

- **2026-11-05 (Bobby): automatic Supabase load.** This skill's extraction runs load qualifying rows under the
  Datapoint Filter's Auto-load policy, exactly as if `twitter-digest` were listed in its scope. "Stage only", "dry
  run" or "don't upload" turns it off for a run.
- **2026-11-06 (Bobby): dry run.** "Dry run" or "test run" still writes the run record to the 𝕏 Feed digest (with
  `mode: "dry_run"` and every row `held: "Dry run: not loaded"`), but skips the Supabase load (Step 5) and archiving
  (Step 6). Say so in Inputs.
- **2026-11-05 (Bobby): staging record.** The filter loads "after the digest page is published". For this skill the
  staging record is the run record written to `twitter_runs` in Step 4, not a Notion page. Write it first, then load.
- **2026-11-05 (Bobby): no Notion output page.** Do not create a page under Anthropic Output. The 𝕏 Feed digest plus
  Supabase is the output, and processed source pages move to Archived.

---

## Step 1 — Find the unprocessed X pages

1. Fetch Anthropic Output (`33ba883333de80a6ab40d2ed18985f31`) and list its direct child pages. Keep those whose
   title starts with `X ` or `AI Build & Financing Sweep` and that sit directly under Anthropic Output, not under Archived. Pages still sitting there
   are unprocessed by definition, because every run archives what it reads.
2. Default window: every unprocessed page. If Bobby gives a window ("last 48 hours", "since Monday"), keep only the
   pages whose title date or creation time falls inside it, and leave the rest in place for the next run.
3. Fetch each page in full. Check `truncated` / `unknown_block_ids` and fetch any omitted subtree before using it.
4. If no unprocessed pages exist, tell Bobby in one line, write nothing, and stop.

**Unit of reading = the post, not the bullet.** Each Grok bullet links one or more X posts (`x.com/<handle>/status/<id>`).
`AI Build & Financing Sweep` pages are web + X sweeps: their items cite articles and filings rather than posts.
Treat each item as a post whose URL is the cited source; when an item has no link, use the sweep page's URL and make
the sweep page the `secondary_source`. Their "Cut" lines are useful negatives: do not re-admit what they cut without
new evidence.

Build a working list of posts with: handle, post URL, post date (from the status ID's date where the page gives it,
else the page's window), the claim, tickers, numbers, the page and section it came from, and the page's own
impact dots. Save it to a scratch file; Steps 2 and 3 work from it. Keep each page's header stats (posts read, posts
kept, window) for Inputs.

---

## Step 2 — Datapoints (Datapoint Filter as the single gate)

Apply the filter's admission test (relevance, consequence, evidence, increment), its stored-evidence check and its
compression standard to each candidate claim. Keep or Remove only; zero kept from a page is a valid result.

X-specific points (everything else is in the filter):
- **Provenance before admission.** Most X posts relay someone else: a company print, a TrendForce or SemiAnalysis
  note, a broker, a Korean or Taiwanese media report. Attribute to the origin. `primary_source` is the origin
  ("AMD 3Q26 earnings call", "TrendForce", "Korean media (via @jukan05)"); `secondary_source` is the post:
  `@handle on X, YYYY-MM-DD, <post URL>`. Only when the account itself is the origin (its own checks or analysis)
  is the handle the `primary_source`.
- **`source_type` follows the origin, never the channel:** `company` for management statements, `independent_research`
  for TrendForce / SemiAnalysis / independent firms, `sell_side` for brokers, `news` for media reports, and
  `twitter` only when the X account is itself the origin.
- **Relays are one event.** Five accounts posting the same AMD guide is one datapoint (cite the fullest), but it is
  also five mentions for Most Talked About. Count mentions in Step 3, not here.
- **Earnings recaps.** A print relayed on X is the company's disclosure. Beats and misses vs consensus fail
  admission; guide changes, segment shifts and new disclosures can pass.
- **Rumor and opinion.** "Rumor" or "reportedly" items keep the hedge in `evidence_text` and take `low` or `medium`
  confidence. Low confidence is held, not loaded. Pure opinion fails unless the filter's widely-repeated-views
  rule (3+ independent sources in the window) admits it.
- **Company mapping** comes from the Companies DB only. Names outside it can still be kept if they pass.
- **Stored-evidence check in practice** (2026-11-06 test). Grok pages repeat each other and the other digests, so
  expect roughly 40% of candidates to be duplicates. Resolve every ticker in one `research_directory` query, then
  run the 45-day lookup **per research_id with a per-ID row cap** (the filter's `row_number()` query). A single
  `ilike` query ordered by `research_id` with one `limit` lets NVDA/AMD crowd out every other name. Industry series
  with no company `research_id` (Census DC construction, TrendForce totals with no single beneficiary) are held
  with the reason "Industry series: no research_id", not forced onto a ticker.

Stage each kept row in the nine-field entry contract exactly. Keep the post URL with the row for display.

---

## Step 3 — The conversation sections

Work from the full post list (kept and removed), because the conversation is about what people say, not only what
passes the filter. Every line links at least one post.

### 🔥 Hot Topic (1, sometimes 2)
The single debate that dominated this window and is moving fastest versus the prior run. Pick it by number of
distinct accounts × change in mentions vs baseline, weighted toward Tier 1–2 names. Give:
- **What it is**, one line, with the key number.
- **Bull side / Bear side**, one line each, with handles.
- **Who it touches**: tickers, with benefit or harm.
- **Why now**: the trigger (a print, a policy event, a report).
- **Accounts**: distinct count, and the change vs the last run.

### 📢 Callouts
Fixed caps, honest fill; never pad, skip an empty sub-section.
- 🎯 **Biggest datapoint** (1)
- 🟢 **Most positive** (up to 5)
- 🔴 **Most negative** (up to 5)
- 🔄 **Inflections** (up to 5): acceleration or deceleration, pricing regime changes, first-time disclosures,
  supply/demand language appearing or flipping.

Each line: impact dot, **ticker**, the change with **numbers bolded**, `YYYY-MM-DD`, post link. Every callout must
trace to a kept datapoint.

### 🔄 What's Changing
Shifts against the prior run's record and against what the accounts were saying before. Examples: a number that
moved (lead times, contract length, pricing), a stance that reversed, a topic that was quiet and is now loud, or the
reverse. Each line states **was → now**, with dates and links. A first run says "baseline only" and lists the
starting positions instead.

### 📈 Most Talked About
A leaderboard of tickers and topics by mentions. One row each: ticker or topic, **mentions** (posts), **accounts**
(distinct handles), **Δ vs last run**, and the gist in a few words. Top 15 tickers, top 8 topics. Count relays here.
Counts come from what the Grok pages surfaced, not all of X; say that in the tab's subtitle.

### 🧵 Key Themes
Usually 2–5. One strong theme beats five thin ones. For each: **what is changing** (with numbers), **who benefits /
who loses** (named companies, mechanism, size where the evidence supports it), **evidence** (tickers + links) and
**what would prove it wrong**. A theme built from one relayed claim is a datapoint, not a theme. Do not invent
quantification.

### 📊 Datapoints
Kept rows grouped by ticker, alphabetical. Each: impact dot, **TICKER**, category, confidence, date, origin via
@handle with link, evidence text with numbers bolded, and the load status (`SB #id` or `Held: reason`).

### 📥 Inputs
Pages read (title, link, window, posts read/kept per the page), pages skipped and why, kept vs removed per page,
filter version, feedback toggles read or missing, stored-evidence check scope, the 📤 Supabase load block, rule
conflicts, and anything that failed.

---

## Step 4 — Write the run record to Bobby Tech Daily (checkpoint)

1. **Check the tab exists.** `Artifact` read of the Tech Daily URL (no `path`; the page is ~13MB, so only confirm
   it contains `twitter-digest tab v2`). If the digest section is missing (for example a nightly rebuild dropped it): read the
   url without `path` (so a republish is allowed), save the page with `path: "index.html"`, run
   `python3 scripts/add_twitter_digest.py <saved index.html> <patched index.html>`, and publish the patched file to the
   same url with `files` kept as they are. Exit code 2 means the page layout changed: skip the re-add, still write
   the record, and tell Bobby the tab needs a manual fix.
2. **Write the record** with `ArtifactData` action `set`, collection `twitter_runs`, doc id `YYYY-MM-DDTHHMM` (run
   time, ET). The shape is in `references/run-record.md`. Write it as soon as Steps 2–3 are done,
   with Datapoints marked `staged`, so a record exists even if the load fails.
3. Do not republish the page for a normal run. The tab reads records from the database, so a new record appears
   without a rebuild. Republishing a 13MB page each run risks a conflict with the nightly refresh.

---

## Step 5 — Supabase load

Follow the filter's Auto-load policy sections A–D exactly: destination check, stored-evidence check (already used
in Step 2), load gate, one multi-row insert, read-back. Then `ArtifactData` action `update` on the same run record:
set each datapoint's `sb` to the loaded ID or `held` to the reason, and fill the `supabase` block. If the load fails
entirely, the run record is the staging record; say so plainly.

---

## Step 6 — Archive the processed pages

Only after Step 4 has written the record (and Step 5 has finished or failed cleanly), move every page read in Step 1
to Archived with `mcp__Notion__notion-move-pages` (parent `40da883333de81a28d02ca1fdae930d5`), in one call. Do not
move skipped pages (Follow Audit / Follow List), pages outside a window Bobby set, or any page whose fetch was
truncated and not completed. List what moved in Inputs. Never delete a page.

---

## Chat reply

Four lines at most, then the footer:
1. The Hot Topic in one sentence.
2. The biggest datapoint.
3. Pages read and archived, with mentions and accounts counted.
4. `Supabase: N loaded (IDs a–b) · H held · D duplicates skipped · F failed`

Then `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.

---

## Final check

- [ ] Every page read was fetched in full; skipped pages listed with reasons
- [ ] Every kept datapoint passes the filter; `primary_source` is the origin, not the relaying handle, unless the account is the origin
- [ ] Every callout and theme traces to a kept datapoint; every line has a post link
- [ ] Hot Topic, What's Changing and Most Talked About compare against the prior run record (or say "first run")
- [ ] Opinion and chatter appear only in the conversation sections, labeled as such
- [ ] Run record written before the Supabase load; `sb` / `held` filled after it
- [ ] Only processed pages moved to Archived, and only after the record was written
- [ ] Footer with the token estimate

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
