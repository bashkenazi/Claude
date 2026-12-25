---
name: "datapoint-organizer-old"
description: "Data point organization skill for Bobby Ashkenazi (SRS Investment Management). Takes a large uploaded PDF of research on a single company, extracts every data point in the entire file, buckets them into user-defined per-company sections, deduplicates, cleans/shortens the language, sorts newest-first, bolds what matters, and writes a formatted page under the Anthropic Output Notion parent. Always use this skill when Bobby uploads a large PDF and says \"organize these data points\", \"organize my data points\", \"run the datapoint organizer\", \"extract and organize the data points from this PDF\", \"bucket these data points for [ticker]\", or any phrase implying he wants a big research PDF turned into a clean, section-bucketed, deduplicated, recency-sorted data point page. Also trigger when Bobby uploads a long company PDF and asks for the data points pulled out and organized into sections.\n"
---

# Data Point Organizer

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

Turns a large company research PDF into a clean, deduplicated, recency-sorted set of data points, bucketed into sections Bobby defines per company, and writes the result to a Notion page under the Anthropic Output parent.

The whole point is to compress a sprawling file into something Bobby can scan in seconds: tight bullets, newest first, important things bolded, long ones collapsed behind a summary line. Recency drives the order; importance drives the bolding.

---

## Inputs

1. **A large PDF** — uploaded by Bobby, covering one company. Extract data points from the ENTIRE file, not a sample.
2. **Sections** — the buckets to organize into. These differ by company, so they come from Bobby. He may give them in his opening message; if not, prompt for them (see Step 1).
3. **Ticker / company** — usually obvious from the PDF or Bobby's message; infer it, confirm only if genuinely ambiguous.

---

## Output Destination — IMPORTANT

**The page lives exclusively under the Anthropic Output page (ID: `33ba883333de80a6ab40d2ed18985f31`).** That is the only parent. One sub-page per run, titled `[TICKER] — Data Points`. If a page with that title already exists for the ticker, update it in place rather than creating a duplicate.

---

## Step 0 — Read standing rules from Notion

Before anything else, read the feedback page for standing rules that may override defaults:

- Feedback page: **OpenClaw Agent Feedback** `33aa883333de817c853ef25feefea41d` (single consolidated feedback page)
- Read "Global Feedback to be read by every agent" and the "Datapoint Organizer Feedback" toggle
- Use Notion MCP `notion-fetch`
- Apply any rules relevant to this skill; they override the defaults below.
- Read the `datapoint-filter` skill's SKILL.md (listed in available skills, e.g.
  `/mnt/skills/plugins/datapoint-filter/SKILL.md`) and its `references/entry-contract.md`. This skill uses the
  filter's **sourcing, consolidation and compression standards** and its **field definitions** (date, primary and
  secondary source). It does **not** apply the filter's admission test: this skill's purpose is to capture every data
  point in the file (named override). If the filter skill cannot be found, stop and tell Bobby.

---

## Step-by-Step Workflow

### Step 1 — Confirm sections (the only stop)

Determine the ticker, then settle the sections:

- **If Bobby listed sections** in his message → use them, in the order he gave them.
- **If he didn't** → ask, using a single batched prompt (`ask_user_input_v0` if the option set is clean, otherwise a short inline question). Example: "What sections do you want for [TICKER]?" Do not invent sections silently.

Always append a final **Other** section for data points that don't fit any named bucket. If Other ends up empty, drop it.

This is the only check-in. After sections are set, execute the rest autonomously — no mid-run approval gates.

### Step 2 — Read the entire PDF

The PDF is large; the goal is full coverage, not a skim.

- Read it from `/mnt/user-data/uploads/`. If only the path is in context (content not inlined), consult `/mnt/skills/public/pdf-reading/SKILL.md` for the right extraction approach.
- Process the whole file in chunks if needed. Track page coverage so nothing is skipped. A missed late-file section is the most common failure — guard against it.
- A "data point" is any concrete, dated-or-datable factual claim: a metric, a channel-check reading, a guidance figure, a pricing move, a capacity number, a management statement of substance. Skip pure opinion, boilerplate, and restated definitions.

### Step 3 — Extract, date, and source each data point

For every data point, capture:

- **Date** — the `event_date` per the filter: when the information was first published by its attributable source, not the PDF's date or the period described. Normalize to `YYYY-MM-DD`. If only a month or quarter is knowable, use the best-supported date and don't fabricate precision; if no date is recoverable, place it last in its section and leave the date field as `YYYY-MM-DD` unknown-marked (`undated`).
- **Primary source** — the originating source per the filter (e.g., company IR, the analyst/firm's own checks, the channel-check provider).
- **Secondary source** — the intermediary that relayed it, per the filter. Leave blank on the page if none. Relays of one origin are not corroboration.

### Step 4 — Bucket into sections

Assign each data point to the single best-fit section. Don't place the same point in two sections — pick the best home. Anything that fits nothing goes to **Other**.

### Step 5 — Deduplicate

Collapse duplicates and near-duplicates (same fact, restated). When merging:

- Keep the **most recent date**.
- Keep the **richest detail** — combine specifics so no number or nuance is lost.
- If two readings genuinely conflict or show a trend over time, keep both (that's signal, not duplication).
- Follow the filter's consolidation rules: one underlying event is one point; never erase counterevidence.

### Step 6 — Clean and shorten the language

Rewrite every bullet to be tighter and more scannable **without losing any important data**:

- Cut filler, hedging, and throat-clearing. Active voice. Abbreviated language is fine ("mgmt", "QoQ", "bps", "guide", "vs cons").
- **Preserve every figure, unit, and qualifier exactly** — never round, drop, or soften a number.
- Apply the filter's compression standard (lead with the fact and numbers; preserve every material qualifier; no ambiguous shorthand).
- The result should read fast. Look to the house style of the other SRS skills (e.g. notion-cleaner, plain-summarizer): terse, number-forward bullets.

### Step 7 — Sort and format each section

Within each section, sort **newest date first**, oldest last; undated points sit at the bottom.

Every data point uses this exact lead format, then the cleaned content:

```
Date: YYYY-MM-DD | primary source: [...] | secondary source: [...]
```

- **Short data point (≤2 sentences)** → a single bullet: the lead line, then the cleaned text.
- **Long data point (>2 sentences)** → a sub-toggle: the `<summary>` is a tight one-line synopsis (with the lead line), and the fuller detail nests inside.

**Bolding — importance:**
- Bold the key figures/words inside a bullet.
- If an entire data point is one of the most important in its section, you may bold the whole bullet to make it pop. Use this sparingly so it stays meaningful — recency still drives order; bolding is the importance layer.

See `references/output-format.md` for the exact Notion scaffold and worked examples.

### Step 8 — Write to Notion

- Search under Anthropic Output (`33ba883333de80a6ab40d2ed18985f31`) for an existing `[TICKER] — Data Points` page.
- **If found** → update in place. **If not** → create it under that parent.
- Render sections as the visible `##` toggles, in the order Bobby gave them, with **Other** last.
- End the page with a footer at the very bottom: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.

### Step 9 — Data-loss check

Before declaring done, verify nothing of substance was dropped. The risk in a large file is silent loss — a late-file section skimmed, a data point that fit no bucket and quietly vanished, a figure mangled in the rewrite. Catch it here.

Do a structured pass back against the source, not a vibe check:

- **Count reconciliation.** Tally distinct data points found in the source vs. data points written to the page. They won't match exactly — dedup collapses some — but the gap should be fully explained by merges. If `found − written` is larger than the number of dedup merges you made, points went missing; find them.
- **Section-by-section coverage.** For each region of the source, confirm its data points landed somewhere on the page. Pay special attention to the **last ~20% of the file** — late-file content is the most common casualty in a large-PDF pass.
- **Orphan sweep.** Scan for any data point that matched no named section and confirm it went to **Other** rather than being dropped. Empty Other only means "nothing was orphaned," not "nothing fit."
- **Figure integrity spot-check.** Sample a handful of the bolded numbers on the page against the source — confirm units, ranges, and qualifiers (vs cons, qq/yy, dates) survived the shortening intact.

If anything is missing or altered, fix it before Step 10. Then report what the check found.

### Step 10 — Confirm

Tell Bobby briefly: section list, count of data points per section, how many duplicates were collapsed, **the result of the data-loss check (points found vs. written, with the gap explained by dedup; any gaps found and fixed)**, anything that couldn't be confidently dated or classified, and the page URL.

---

## Key Rules

- **Sections come from Bobby** — prompt for them if not given; never invent them silently. Always add **Other** last (drop if empty).
- **Whole file** — extract from the entire PDF; guard against dropping late-file content.
- **One section per data point** — no cross-posting.
- **Dedup** — collapse restatements (keep newest date + richest detail); keep genuine conflicts/trends.
- **Clean and shorten everything** — reword tighter, abbreviated language OK, but **preserve every figure and qualifier exactly**.
- **Recency sort** — newest first within each section; undated last.
- **Lead line, every point** — `Date: YYYY-MM-DD | primary source: | secondary source: |`, fill what you have.
- **Sub-toggle** when a point runs past 2 sentences (synopsis summary line + nested detail).
- **Bold importance** — key figures always; whole bullet only for the standouts, used sparingly.
- **Output** — one `[TICKER] — Data Points` page under Anthropic Output (`33ba883333de80a6ab40d2ed18985f31`); update in place if it exists.
- **Data-loss check** — before finishing, reconcile points-found vs. points-written (gap must be explained by dedup merges), confirm late-file and orphan content landed somewhere, spot-check figure integrity, and fix anything missing.
- **Footer** — `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)` at the very bottom.

---

## Reference Files

- `references/output-format.md` — Exact Notion scaffold, the lead-line format, short-vs-long bullet handling, bolding, and worked examples.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
