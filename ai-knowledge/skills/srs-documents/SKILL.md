---
name: srs-documents
description: Cross-source company-document research over Quartr, Retail Eye, Cleveland, BWG, and Third Bridge in one place. Use whenever a request involves company documents - earnings-call transcripts, official filings such as 10-K, 10-Q, 8-K, 20-F, annual and interim reports, slide decks, consumer channel checks, sell-side channel notes, expert-network panels, or expert-call interviews. Discover files first, then analyze or compare them by index. Routes through the srs_documents and srs_documents_analyze MCP tools.
user-invocable: true
argument-hint: "company or ticker, plus optional what-to-find-out"
---

# SRS Documents (cross-source company research)

**`srs_documents` and `srs_documents_analyze` come from the `SRS MCP` connector.**

Cross-source company-document research over five providers in one place:

- **Quartr** — earnings transcripts, official filings (10-K/10-Q/8-K/20-F, annual/interim), slide decks.
- **Retail Eye** — channel-check reports. One PDF released per week, covering many different companies.
- **Cleveland Research** — channel-check reports, analsysis and modelling, earnings call recaps. Regular docs (1/2 per quarter) for covered companies, as well as additional docs on industries and non-covered companies.
- **BWG** — expert-network primary research - panel synopses + transcripts, thesis/datapoints
  once LLM-graded). Irregularly published on companies and industries.
- **Third Bridge** — expert-call interview transcripts (Forum / Community / Primer), with the
  provider's own key-insights summary when supplied. Read live from Third Bridge's Snowflake share.
All five are **primary company-research sources** — use them for any normal document question.
Use the `sources` parameter to include or exclude sources.

Podcast / YouTube / RSS media transcripts are **not here**.

**Broker research is not here either — it is AlphaSense.** Sell-side notes, ratings changes and
price targets, and AlphaSense's Tegus expert calls, come from `alphasense_genai` (see the
`alphasense` skill). For an expert-call question or a theme to test where the user hasn't named a
source, run `srs_documents` with `document_type=["expert_calls"]` (BWG, Cleveland, Third Bridge)
**and** `alphasense_genai` in the same turn, then combine them, citing each side by its own ids.
"Check Third Bridge for…" is `srs_documents(sources=["third_bridge"])` alone.

## Two-tool flow (always discovery first)

1. **DISCOVER — `srs_documents(tickers=[...])`.** Zero LLM cost. Resolves every source in
   parallel and returns a `group_id` + a `by_source` file list. On a UI host (claude.ai /
   Desktop) it also renders an interactive browser widget; on Claude Code the same list comes
   back as text. **Never pass a `prompt` here** — discovery only lists files, it does not answer.
2. **ANALYZE / COMPARE — `srs_documents_analyze(action=..., group_id=..., ...)`.**
   - `action="analyze"` — LLM summary / Q&A per selected doc.
   - `action="compare"` — pairwise diff of documents.

The user already sees every doc in the widget, so don't re-list them all — give a one-line
coverage summary (total + per-source counts; note any failed sources from the `errors` map).

### Two interaction modes — branch on what the user asked

- **Inventory ask** ("what do we have on Burlington", "pull everything on BURL", "what's the
  latest coverage") → **discovery only.** Run `srs_documents`, give the one-line coverage
  summary, and **stop there** — no analysis. Then ask what they'd like to dig into.
- **Specific question** ("what did Burlington say about margins last quarter", "compare the last
  3 annual reports", "what's the Cleveland read on Burlington") → **don't pause to ask.** Run
  discovery, then **immediately** drive `srs_documents_analyze` (analyze or compare)
  yourself, inferring the right `indices` / `source` / `document_type` and the company-anchored
  `prompt` from their question. Only come back to the user with the answer. Re-run discovery
  with a wider window if an expected doc is missing (see below) — still without asking.

## `srs_documents` parameters (discovery)

| Param | Notes |
|---|---|
| `tickers` | **Required unless you pass `names`.** Ticker symbol(s) for the SAME company — the primary key across all sources. The user may say a *name* or a *ticker*; convert a name to its ticker(s) (e.g. "Burlington" → `["BURL"]`). List variants (share classes, ADR vs local) to widen the match; OR-matched. For **non-US** entities pass the local ticker forms (KR needs the `A`-prefix: `["A000660","000660"]`) — Quartr and the Snowflake sources store tickers differently. Omit it for a **name-only** query (see `names`). |
| `names` | **The name handle for the name-aware sources — Cleveland, BWG + Third Bridge** — AND the research-subject anchor for the `topics` screen. **Pass it alongside `tickers` whenever you know the company**, using the *precise* company name (the `entity_name` match is a CONTAINS, so a loose token over-includes). Each ORs a case-insensitive CONTAINS match on `entity_name` into its `entity_ticker` match (one query, results deduped). Use it (1) ALONGSIDE `tickers` for non-US / no-clean-ticker entities (e.g. `["SK Hynix"]`), (2) **WITHOUT any ticker** to reach untickered / private companies — the only way to hit OpenAI, Anthropic, SpaceX, and (3) to sharpen the `topics` screen for **every screened** source (relevance judged with regard to this company), not just the name-aware ones — Quartr is never screened. **Ignored for resolution by Quartr** (ticker + country) **and Retail Eye** (no name column) — a name-only query returns nothing from those two. It still anchors the screen for the *screened* sources; it does nothing for Quartr, which is never screened. |
| `sources` | Subset of `["quartr","retail_eye","cleveland","bwg","third_bridge"]`. Default: all five. |
| `country` | **Quartr-only.** ISO-3166-1 alpha-2. `"US"` = fast path (default); `"NA"` = broad search (retry when a country lookup finds nothing). Ignored by Retail Eye / Cleveland / BWG / Third Bridge. |
| `document_type` | Optional **cross-source content-type ARRAY** (omit ⇒ all types); AND-combined with `sources`. Buckets: `company_transcript` / `filing` / `company_slides` (Quartr), `channel_research` (Retail Eye + Cleveland research notes & earnings recaps), `expert_calls` (BWG + Third Bridge + Cleveland channel commentary). A source that serves none of the requested buckets returns 0 docs. e.g. `["channel_research"]` + `sources=["cleveland"]` = just Cleveland's channel research. |
| `num_periods` | Periods of coverage. Default to 2 quarters. **Re-run wider when an expected document is missing** (see below). |
| `period_type` | `"quarter"` (default) or `"year"`. |
| `start_date` | Optional `YYYY-MM-DD` anchor. **Prefer to omit** (see date handling). |
| `topics` | Optional **topic relevance screen** (array, ≤8). When set, each discovered doc is screened by a cheap LLM and the response lists ONLY the relevant ones. Pass `tickers`/`names` so the screen is anchored to the company. The widget retains its `why` reasons; the model-facing list stays compact. See "Topic screening" below. |

Each discovered doc has a tiered **`index`** (`QR.1` = Quartr, `RE.2` = Retail Eye, `CL.1` =
Cleveland, `BW.1` = BWG, `TB.1` = Third Bridge). Use the id exactly as returned; lower-case
ids from older chats are still accepted. Non-Quartr docs carry `title`, `date`, and `kind`.
**Quartr docs carry `event_title`, `date`, `document_type`, `document_subtype`, plus
`fiscalYear` / `fiscalPeriod`** — use these to pick the right document. The source is
the enclosing `by_source` group; individual docs do not repeat `source` or `stage`.

### Resolving the company (ticker-first, name-fallback)

The user can give either a company **name** or a **ticker**. **Pass BOTH whenever you know the
company** — the ticker symbol(s) in `tickers` and the precise company name in `names`. Beyond
resolving the name-aware sources for non-US / no-clean-ticker entities, `names` is the research
subject the `topics` screen judges relevance against, so passing it sharpens screening for every
screened source (Quartr is never screened). Each source resolves differently:

- **Quartr** matches on `(tickers, country)`. `country="US"` (default) is the fast path. On a
  0-match / `company_not_found` / `company_ambiguous`, retry with extra ticker variants and/or
  `country="NA"` (broad — drops the country filter). Per-market quirks exist (KR needs an `A`
  prefix, MX uses a space-separated series like `WALMEX *`, HK uses no leading zeros). On
  failure the response's `errors.quartr` string carries the **country-aware `hint`** (not-found)
  or the **candidate roster** (ambiguous) — use it to retry or disambiguate, or ask the user.
  Quartr ignores `names`.
- **Cleveland + BWG** match their stored `entity_ticker`; **when you pass `names`, a
  case-insensitive CONTAINS match on `entity_name` is OR-ed into the same query** (results
  deduped). This is what reaches non-US entities: Cleveland stores "SK Hynix" with
  `entity_ticker=NULL`, and BWG stores it under local KR tickers (`A000660`/`000660`) that a
  partial or US-ticker-only call misses — `names=["SK Hynix"]` lands them regardless.
- **Retail Eye** ignores `country` and `names`; it matches the **first token of each ticker**
  against its stored US entity tickers (there is no company-name column). A US ticker (e.g.
  `BURL`) hits it; a non-US entity will have **no** Retail Eye coverage — that's expected (a
  US-centric consumer source), not an error; say so in the coverage summary.
- **Third Bridge** matches each interview's **target companies** only: a target's own ticker or
  name, OR its public parent's ticker or name (tickers exact, names CONTAINS). Companies merely
  discussed in the call are never matched. A third of its index has no ticker, so `names` matters
  as much as `tickers`. `country` is ignored (Third Bridge stores domicile, not listing).
  **Parent vs subsidiary:** a parent's ticker/name also returns calls on its subsidiaries. When
  the user asks about ONE subsidiary, pass only that subsidiary's name and do not add the parent
  ticker. Each doc carries `matched_companies` with `matched_on` showing why it matched.

**Worked example — SK Hynix (non-US, no clean US ticker):**
`srs_documents(tickers=["A000660","000660"], names=["SK Hynix"], country="KR")` →
Quartr resolves via the KR ticker; Cleveland's `entity_ticker` is NULL so the name predicate
carries it (≈5 docs); BWG matches the KR tickers OR the name (≈36 docs); Retail Eye returns
nothing (expected). Passing `names` also protects against a partial ticker (e.g. just
`["000660"]`) that would otherwise match only BWG's 1-doc variant.

## Quartr date-range handling — start at the default, then widen deliberately

Quartr fiscal years are offset per company and filings lag: a **"FY2025" 10-K can be _dated_ in
2026**, and quarter labels differ company-to-company. A tight calendar window silently misses
the doc the user wants. So:

- **Normal discovery starts small.** Prefer lookback (omit `start_date`) with `num_periods=2,
  period_type="quarter"`; only pass `start_date` when the user gives an explicit calendar
  anchor. (Hard cap is 8 years / 96 months, enforced by Quartr — don't exceed.)
- **Filter at analyze/compare by `index`,** using the `fiscalYear` / `fiscalPeriod` on each item
  to select the right doc — **not** the calendar date. E.g. pick the item whose
  `fiscalYear=2025`, regardless of its 2026 `date`.
- **Re-run discovery wider if an expected doc is missing.** Discovery without `topics` is cheap
  (zero-LLM): if a specific FY filing or recent transcript isn't listed, widen the search (more
  periods, `period_type="year"`, or a `start_date` anchor) before concluding it doesn't exist.

**Third Bridge windows differ.** No filing buffer is applied: the window is exactly `num_periods`
(or `[start_date, start_date + num_periods)`). A call qualifies when its interview date **or** its
publication date falls inside, because Third Bridge often publishes weeks after the interview.
Each doc reports both (`date` = interview, `uploaded_date` = published). Heavily covered names
(e.g. NVDA, ~180 calls a quarter) can hit `too_many_docs`; narrow the window or `sources`.

## Which content types answer which question

`document_type` (see the param table) narrows discovery by content bucket. Pick by the shape of
the ask — and when unsure, **cast a wider net and analyze more documents**, not fewer:

- **Vague / open-ended** — "what is management saying about X", commentary, strategy, tone,
  outlook → primarily **`company_transcript`** (both earnings calls AND conferences), then
  corroborate the hard facts with **`filing`** and **`company_slides`**.
  - **Conference transcripts are just as useful and insightful as earnings-call transcripts** —
    unless the user says otherwise, treat them as equally weighted. When a Quartr search returns
    both, don't quietly prefer the earnings calls or drop the conferences from the analyze set:
    conference and investor-day Q&A is often where management is least scripted.
- **Specific factual** — a single line item, a particular disclosure, a segment number → you can
  go straight to **`filing`**.
- **Channel / demand / expert reads** — **`channel_research`** (Retail Eye + Cleveland notes) and
  **`expert_calls`** (BWG + Third Bridge + Cleveland channel commentary).
- Omit `document_type` entirely to let every bucket through — the safe default when the question
  spans more than one.

## Topic screening — filter a wide net down to what's relevant

For a **wide-net topical question** — "everything our sources say about **daily active users** at
RBLX", "which of these docs touch **AI infrastructure** / **pricing** / **China exposure**" — pass
`topics=[...]` on discovery. After the deterministic search, each candidate doc is screened by a
cheap LLM for relevance to **any** of the topics, and the response returns **only the relevant
docs** (plus a `screening` block with `screened` / `relevant` / `not_screened` counts and a `note`).
Each relevant doc carries a `why` list — the one-line reasons it matched.

- **Anchor it to the company.** Pass `tickers` and the precise `names` so the screen judges
  relevance **with regard to that company** (a topic discussed about a competitor named in passing
  is discounted). The company you pass IS the research subject the screen sees.

- **Quartr is NOT screened — the filter narrows the OTHER sources only.** Every Quartr document
  (transcripts, filings, slides) comes back in full and is counted under `not_screened`. A
  company's own transcript or 10-K is almost always worth analyzing, so it isn't worth a filter
  that would have to parse the whole PDF to apply. If a Quartr-only discovery is all you need,
  don't bother with `topics` at all — there'd be nothing to screen.
- **Third Bridge is NOT screened either.** Its only summary is the provider-written key insights,
  so its documents also come back in full under `not_screened`.
- **Narrow before screening.** `topics` makes discovery a synchronous LLM wait, so start with
  the default date window and use `document_type` and/or `sources` when the question permits.
  The relevance gate is `mentioned` on ANY topic; keep topics short and distinct (they're
  OR-combined). A plain inventory ask has no screen, so a wider discovery window is fine.
- **What gets screened:** each source's SUMMARY — BWG / Cleveland / Retail Eye extractions, taking
  all entities in the doc. One batched read per source, so screening latency scales with the number
  of docs from those three, not with document size.
- **Indices still span the FULL set.** The screen only changes what the *response* lists; every
  discovered doc keeps its `index` and stays analyzable. So `srs_documents_analyze` can target a
  doc the screen filtered out if you have reason to.
- **In the widget** the user sees the relevant docs by default (with the `why` reasons) and can
  toggle "Show all" to see the full result. The same `why` reasons show on the ephemeral
  dashboard; they are intentionally omitted from the model-facing response.
- **Cost + latency:** this is the ONE discovery path that calls an LLM (a cheap per-doc model), and
  it's a synchronous wait. Don't use `topics` for a plain inventory ask; use it when the user's
  question is genuinely about a topic across many docs.
- **When NOT to use it:** a single-doc or single-period question (just analyze it), or when the user
  wants the full inventory (discover without `topics`).
- **React to a `too_many_docs` error.** If discovery returns `{"error": "too_many_docs", ...}`,
  the request was too wide for one discovery response — no `group_id` was registered, so nothing
  is analyzable yet. Tell the user how many documents were found (`documents_found`) and offer a
  narrower re-run using dates, `document_type`, `sources`, fewer `tickers`/`names`, or fewer topics.
- **A `"capped": true` on one source's entry** means that source's own resolve-time safety limit
  was hit (a defence-in-depth backstop, essentially never expected to fire) — there may be more of
  that source's documents than shown; narrow further if the user needs full coverage of it.

## `srs_documents_analyze` parameters

| Param | Notes |
|---|---|
| `action` | `"analyze"` or `"compare"`. |
| `group_id` | From the prior discovery call. Durable — a run is archived, so you can analyze it days or weeks later in the same chat. A rehydrated run answers against the exact document text the earlier turns saw, but starts a fresh analysis rather than continuing the previous per-document conversation. |
| `prompt` | Analyze: **required** question. Compare: optional focus. **Always name the company** — some sources (e.g. Retail Eye) put many companies in one report, so an un-anchored question reads the wrong one. |
| `indices` | Tiered ids (`["QR.1","CL.2"]`, either case). Source wildcard `<code>.*` (`QR.*`/`RE.*`/`CL.*`/`BW.*`/`TB.*`) = all of that source's docs in list order; mix with explicit ids. `q.*` and `q.<n>` remain accepted aliases for a Quartr `QR.*` id. Optional for analyze (omit = all, or scope with `source`); **required for compare** (≥2, ordered). |
| `source` | Analyze-only scope: run just this source's docs. |

**Compare semantics:** diffs run on **adjacent pairs** of the ordered `indices` — N ids → N−1
diffs (4 annual reports → 3 sequential diffs). **Cap: 8 comparisons (≤9 ids).** Order ids
chronologically (earliest → latest) so each diff reads baseline → later.

**Analyze cap is response-budget-derived.** The server divides its 50,000-token response budget
by the expected per-document answer size. Selecting more than that derived cap (e.g. `QR.*` over
a wide group) returns `too_many_docs` — narrow with `indices` (the screened-relevant ids are
ideal here) or `source`, or run several analyze calls.

### Verify the response is yours before reading it

Every `srs_documents_analyze` response — success **and** every error — echoes back
`group_id` and `prompt_echo`. **Check both against what you sent before you use the
content.** If either doesn't match:

- **Do not read, summarise, quote, or reason over the response.** It belongs to a
  different request.
- Re-issue your call, then report the mismatch to the user if it recurs.

This is not hypothetical. When several research threads run concurrently over one MCP
connection, a transport-level defect can hand one caller another caller's complete
response — right shape, plausible content, wrong company. It happened on 2026-08-04:
Natera analysis surfaced inside GeneDx work. The wrong answer looks entirely
convincing, so these two fields are the only in-band signal that anything is amiss —
which makes checking them cheap and skipping them expensive.

Also treat `selected_indices` as load-bearing: if it doesn't cover the `indices` you
asked for, you are looking at a different selection than you requested.

### Check `failed_count` before you answer

Documents fail one at a time: a failed one comes back as a row with `answer: null` and
an `error`, beside rows that succeeded. When `failed_count` is above zero, the response
also carries a `failed` list and a `warning`. **Tell the user which documents failed and
why** (the `error` text says what to do, e.g. re-run `srs_documents`), and do not present
the remaining answers as the full picture. `compare` reports failed pairs the same way.

## Output / citation rules

- **Accuracy is non-negotiable.** Quote the documents **verbatim** and report every figure exactly
  as the source states it — never paraphrase a quotation into something the doc didn't say, never
  round or adjust a number, and never fill a gap with a value from memory. If a fact isn't in the
  analyzed docs, say so rather than inferring it. A cited-but-wrong figure is worse than "not found".
- Lead with the answer. Short `### ` headings, tight bullets, **bold the load-bearing numbers**
  (show old → new in compares). Anchor material findings to when the document or underlying event
  happened; distinguish disclosed facts, expectations, and later outcomes, and do not infer a
  time-series change the sources do not establish.
- **Cite passages by default.** Every `answer` (and every compare `diff`) carries citation
  markers such as `[QR.2.77]`, placed straight after the text that passage supports. `QR.2` is
  the document and `77` is the passage. When you state a claim, carry its marker across and
  write it as a link, in this exact shape:

  `([QR.2.77](<dashboard_url>?doc=QR.2.77))`

  The visible text is the marker's label, unchanged, inside round brackets, and the URL is the
  response's `dashboard_url` + `?doc=` + that same label. Use this one shape everywhere — in
  chat and when writing to Notion or anywhere else that takes markdown (round brackets, never
  `[[…]]`, which Notion reads as a page mention). Two passages on one claim:
  `([QR.2.77](<…>?doc=QR.2.77), [QR.2.78](<…>?doc=QR.2.78))`.
- **Never renumber, reorder, merge or invent a label.** A marker is tied to the exact claim it
  follows; attach it only to a claim that says what that text says. When you combine answers
  across documents, each claim keeps the marker from the document it came from. One marker
  per claim is usually enough; keep at most two.
- **A document link is the exception**, in the same shape without the passage:
  `([QR.2](<dashboard_url>?doc=QR.2))`. Use it only when no marker applies:
  - a claim about the document as a whole — its scope, date, or what it does *not* contain
    (an absence has no passage to cite);
  - a synthesis across many passages, where picking one would be falsely precise;
  - the user asking for the document itself ("send me that Cleveland note");
  - a document whose answer came back with no markers.

  **Never** use a document link for a specific figure or quote. If a figure or quote has no
  marker, say it is uncited rather than dressing it with a document link.
- The label shows the reader what they are opening: `QR.2.77` is a passage, `QR.2` a
  document. Both kinds stay valid after later analysis turns — passage ids are append-only.
- If a response carries `unplaced_citations`, the server could not position that document's
  markers. Those labels are real passages but are not tied to particular sentences — cite the
  document for that answer, not a guessed passage.
- If `dashboard_unavailable` is true, write the labels as plain text (`(QR.2.77)`) and don't
  build any link — it would 404.
- Only these two link shapes exist. Never invent another query parameter, a raw PDF/S3 link,
  or a `&cite=` URL (older chats contain `?doc=qr.2&cite=77` links; they still work, but
  don't produce new ones).
- **Third Bridge analysis** keeps the provider's key insights separate from the interview
  dialogue: cite them separately, and attribute expert views by role and initials only.
- Don't dump raw API responses or internal S3 keys. Don't call `srs_documents_status` —
  it's the widget's internal progress poll.
