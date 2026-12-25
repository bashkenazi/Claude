---
name: "thesis-builder-old"
description: "Thesis synthesis skill for Bobby Ashkenazi (SRS Investment Management). Distills the sprawling, over-time-sloppy research on a covered name — the full Notion thesis page (data points, call notes, earnings toggles), the Data Tracker, 12 months of Supabase research_evidence on the company and its competitors, 18 months of Quartr conference transcripts + the last 4 earnings transcripts (via srs-documents), and the most recent Analyst Day — into a clean, weighted, conviction-rated thesis. Reorganizes by belief, not arrival: Summary Pitch and per-tenet conviction on top, a canonical datapoint library organized by tenet, everything older than ~18 months demoted to Old. Reads the corpus, PROPOSES tenets and the competitor set, waits for Bobby to confirm (the only stop), rates 1-10 conviction, and writes a new \"[TICKER] Thesis - Revised\" page. Use when Bobby says \"build the thesis\", \"clean up my thesis for [ticker]\", \"run thesis builder\", \"what's my thesis on [ticker]\", or \"rate my conviction on [ticker]\"."
compatibility: "Required: Notion MCP (thesis page + call-note tabs + feedback page; writes the Revised page as a sibling), SRS MCP srs_documents / srs_documents_analyze (Quartr transcripts), Supabase MCP execute_sql (project hftouzahniiwigcchvje, read-only here), analyst-day skill. Optional: web search and peer thesis pages for competitor read-through."
---

# Thesis Builder

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.


Take the sea of research that has accumulated on a covered name — which **invariably gets sloppy
over time** — and distill it into a clean, weighted, conviction-rated thesis. The job is
*subtraction*: surface only the most important data points, organized around a small set of agreed
tenets, ranked by recency, weighted by source trust, and scored for conviction. The output should
read fast and tell Bobby what he actually believes and why, with the strongest evidence on top.

**Tenets are the spine.** Every data point belongs to a tenet; conviction is rated per tenet and
overall. Bobby and the skill agree the tenets up front — the skill proposes, Bobby confirms.

**Reorganize by belief, not arrival.** The working page accumulates by accretion — notes in arrival
order, the same fact in three toggles, 2024 takes next to this week's checks. The output is a
**Summary Pitch** (claim-plus-math lines) and per-tenet conviction on top, a **canonical datapoint
library organized by tenet** (one home per fact), and everything older than **~18 months** demoted
to **Old**. A good output is roughly half the source page's size with no lost live signal.

## References

| What | Where |
|---|---|
| Standing rules | OpenClaw Agent Feedback page `33aa883333de817c853ef25feefea41d` (Notion) |
| Output template | `references/template-structure.md` (bundled; modeled on Kioxia Thesis - Revised) |
| Data Tracker | Notion page `32aa883333de8045a48bf6931a309ca9` |
| Supabase | project `hftouzahniiwigcchvje`, tables `research_directory`, `research`, `research_evidence`, `evidence_scores` — **read only**; this skill never writes to Supabase |
| Transcripts | `srs_documents` + `srs_documents_analyze` (SRS MCP), Quartr source |
| Analyst Day | analyst-day skill |

Load the deferred tools in one ToolSearch batch at the start: Notion fetch/search/create-pages,
`mcp__SRS_MCP__srs_documents`, `mcp__SRS_MCP__srs_documents_analyze`, `mcp__Supabase__execute_sql`.

## Run cost tally

Keep an estimated token tally from skill load to delivery; label it "est.". Count every tool call
(N). **In** = size of every tool result and file/skill read (chars ÷ 4 for prose, ÷ 3 for tables,
JSON, number-dense output). **Out** = everything written (tool inputs, page bodies, SQL, chat).
Round to the nearest 1k (0.1k under 10k). Carry the tally across the confirm stop and report the
cumulative total in the page footer and as the last chat line:
`Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.
If run inside another skill, don't print a separate line.

---

## Step 0 — Standing rules + ticker

**A. Standing rules.** `notion-fetch` the OpenClaw Agent Feedback page. The page is large (~350k
characters) and the result spills to a file — slice it with python rather than paging it through
chat. Read in full and apply every rule in both of these sections (dated rules there override this
file):
1. **Global Feedback to be read by every agent** — YYYY-MM-DD dates, the data-point format, bolding,
   and the dot scale (🟢🟢 very positive, 🟢 positive, no dot mixed, 🔴 negative, 🔴🔴 very negative).
2. **Thesis Builder Feedback** — among others: Glossary toggle at the top plus first-use acronym
   expansion; content routing (Thesis holds only Summary Pitch, conviction, tenets, Risks); tenets
   are specific, quantified opinions (tweak Bobby's wording freely); size every data point
   (customer → % of revenue, volume 3x → base + ASP); bottoms-up math to segment revenue vs
   consensus 1-3 years out; customer-exposure tenets get one sub-toggle per customer; sub-tenets in
   sub-toggles, each newest-first (the CRDO good/bad example).

The **Notion Cleaner Feedback → Structure** section also governs the page layout (canonical
sections, Data Points by tenet). `references/template-structure.md` already encodes it; read the
section only to check for rules dated after 2026-11-02.

**B. Ticker.** Resolve a bare name to the ticker. Find the thesis page: known IDs (LITE `28cfeb2a`,
ALAB `9558a6e7`, AMD `94bd1db8`, COHR `0b8710ab`); otherwise `notion-search` for `[TICKER] Thesis`.
If no thesis page exists, tell Bobby — this skill synthesizes an *existing* body of research and is
not an initiation. If a `[TICKER] Thesis - Revised` page already exists, read it too: it is the
prior synthesis (and the fallback source if the original page's toggles no longer fetch, as on INTC), and Bobby's hand edits on it are Tier-1 framing (lift his wording where it still holds).

Don't ask for tenets here; Step 2 proposes them.

---

## Step 1 — Ingest the full corpus

Read everything, then decide what matters.

**A. Notion thesis page (primary).** `notion-fetch` the page and walk **every nested page and every
toggle**, not just the top level: the Thesis section and free-written data points, the Data Points
toggles, the Earnings toggles (per-quarter Summary / Street / Chat / Preview vs Print), and the
**call notes**: open each call's nested page and read all tabs inside it (notes, transcript,
summary). Call notes are first-party management commentary from private meetings and carry the
**highest weight**; capture the call date and that it was a private/IR meeting. The page is messy by
design; read it all.

**B. Data Tracker.** Read the Data Tracker page and every row for the ticker. Treat rows as corpus,
tagged by their stated source and date.

**C. Supabase: subject company, trailing 12 months.** The structured evidence store Bobby's digests
load into. Pull it in full; it is often the densest and most current layer of datapoints.

1. Resolve the company to **every** `research_id` it sits under (some names have two, e.g. Kioxia
   80 and 193), and read the stored competitor names in the same query:
   ```sql
   select d.id, d.ticker, d.company_name, d.subsector,
          r.competition_1, r.competition_2, r.competition_3
   from research_directory d left join research r on r.id = d.id
   where d.ticker ilike '%<TICKER>%' or d.company_name ilike '%<Company name>%';
   ```
   Confirm the company name on each hit; drop false matches. Never invent an ID.
2. Pull every row from the last 12 months with its score:
   ```sql
   select e.id, e.research_id, e.field_key, e.event_date, e.source_type, e.confidence,
          s.score, left(e.primary_source, 60) src, e.evidence_text
   from research_evidence e left join evidence_scores s on s.evidence_id = e.id
   where e.research_id = any(array[<ids>]) and e.event_date >= current_date - 365
   order by e.event_date desc, e.id desc;
   ```
   Heavily covered names return 300-1,300 rows. A large result spills to a file — process it there
   with python (group by `field_key`, scan for the load-bearing figures), not by pasting rows into
   chat. If it errors on size, split by `field_key`.
3. Keep each row's `SB <id>` so it can be cited on the page.

**D. Quartr via srs-documents — conferences (18 months) + last 4 earnings.**
1. Discover: `srs_documents(tickers=[...], names=["<precise company name>"], sources=["quartr"],
   document_type=["company_transcript"], num_periods=6, period_type="quarter")`. Non-US names need
   local ticker forms and `country` (KR `["A000660","000660"]` + `country="KR"`; ASML `NL`;
   Celestica `CA`); on `company_not_found` retry with ticker variants or `country="NA"`. If fewer
   than 4 earnings calls come back, widen (`num_periods=8`) to reach the last four.
2. Select **all conference transcripts in the 18-month window plus the last 4 earnings calls**,
   choosing by each doc's `event_title`, `date`, `fiscalYear` / `fiscalPeriod`. Conferences carry
   the same weight as earnings calls; Q&A at conferences is often the least scripted.
3. Analyze: `srs_documents_analyze(action="analyze", group_id=..., indices=[...], prompt=...)` in
   batches small enough to stay under the response budget (split on `too_many_docs`). The prompt
   names the company and asks for quantified commentary on each business driver (before Step 2) or
   each confirmed tenet (after), with the event date and event type (earnings vs named conference)
   for every data point.
4. Check every response: `group_id` and `prompt_echo` must match what you sent, or discard it and
   re-issue; `selected_indices` must cover your request; if `failed_count` > 0, re-run those docs
   and note any that still fail in Run inputs.
5. **Date authority:** the doc's `date` metadata, not dates asserted in answer prose. Keep the
   passage marker (e.g. `QR.2.77`) so a figure can be traced.

The 18-month Quartr window is the *ingestion* window; the **18-month → Old** rule (Steps 3 and 5)
still decides what stays live.

**E. Analyst Day (always run).** Run the analyst-day skill for the most recent Analyst/Investor Day:
forward targets, TAMs, product growth rates, margin framework, revenue-model inputs. Fold the
targets in as Tier-2 management commentary (`Mgmt (Analyst Day YYYY)`); they feed the
forward/opportunity tenets and the Summary Pitch math. If no Analyst Day exists, note it and skip.

---

## Step 2 — Propose tenets + competitor set, then STOP

From the corpus (weighted toward the thesis page's own framing and any prior Revised page), infer
the **3-6 load-bearing tenets**: the distinct claims that make the position work if true. A tenet is
a falsifiable, quantified opinion ("1.6T ramp takes LITE's DC optical share from ~25% to 35%+ by
CY27"), not a topic ("optical").

Propose the **competitor set** for the Supabase peer pull at the same time: the names from
`competition_1-3`, resolved to `research_id`s in `research_directory`, plus any peer a tenet
clearly turns on. Exclude false matches. When the `competition` fields are empty (e.g. INTC), build
the set from the corpus (competitors, suppliers and customers the tenets turn on) and rank the
candidates by how many of their rows from the last 12 months mention the subject company.

Post both to chat and **stop**:

```
Proposed tenets for [TICKER] — confirm, edit, add, or cut:
1. [Tenet] — [one-line why this is load-bearing]
2. ...

Competitors to pull from Supabase (12 months): SNDK (8), MU (15), Samsung (110), SK Hynix (2) — add or cut?
```

Do not proceed until Bobby responds. Treat his edited lists as final. **This is the only stop**:
once agreed, run Steps 3-6 autonomously to completion. If Bobby pre-supplied tenets at invocation,
confirm them back in one line along with the competitor set and proceed without stopping.

---

## Step 3 — Competitor pull, then assemble data points per tenet

**A. Supabase competitor pull (trailing 12 months).** Competitors carry 400-1,200 rows a year each,
so pull a tenet-aware slice: rows that mention the subject company, competition/TAM rows, and rows
that hit the confirmed tenets' keywords, capped at 100 per competitor and ranked by mentions of the
subject first, then score, then recency:

```sql
select research_id, id, field_key, event_date, source_type, score, src, evidence_text from (
  select e.*, s.score, left(e.primary_source, 60) src,
         row_number() over (partition by e.research_id
           order by (e.evidence_text ~* '(<subject name>|<ticker>)') desc,
                    abs(s.score) desc nulls last, e.event_date desc, e.id desc) rn
  from research_evidence e left join evidence_scores s on s.evidence_id = e.id
  where e.research_id = any(array[<competitor ids>]) and e.event_date >= current_date - 365
    and (e.field_key in ('competition','tam')
         or e.evidence_text ~* '(<subject name>|<ticker>)'
         or e.evidence_text ~* any(array['<tenet keyword>', ...]))
) x where rn <= 100 order by research_id, event_date desc;
```

Tenet keywords are the 3-8 distinctive terms of the confirmed tenets (e.g. `NAND`, `eSSD`, `LTA`,
`BiCS`). Use competitor rows for read-through only: share shifts, pricing, capacity, customer
wins/losses, technology gaps. A competitor row lands on this page only when it bears on a
subject-company tenet. Tag it with the competitor in the source (`Source: Mgmt (MU Q4 call) via SB 41211`).

**B. Peer thesis pages / peer transcripts (conditional).** Only where a tenet's validity turns on a
peer and the Supabase slice isn't enough, fetch the specific peer thesis page or transcript. Don't
sweep the whole peer set.

**C. Assemble.** For each tenet, pull the most important supporting **and** contradicting data
points from the full corpus (page, Data Tracker, Supabase subject + competitors, Quartr, Analyst Day).
Soft cap **~10 per tenet** in the Thesis section; past that you're including noise. Keep contradicting
points, flagged with red dots; a tenet's honest read needs the bear evidence.

**Source weighting (the confidence stack):**

| Tier | Source | Supabase `source_type` mapping |
|---|---|---|
| **1 — highest** | Management in **private / IR meetings** (call-note tabs) | `company` rows whose source is an SRS/IR meeting |
| **2** | Management on **earnings calls, conferences, Analyst Day** | other `company` rows |
| **2 — equal** | **Primary diligence**: Cleveland, Edgewater, SemiAnalysis, BWG/Third Bridge | `independent_research` |
| **3** | **Sell-side**, news, **X/Twitter**, Substack, Reddit | `sell_side`, `news`, `twitter`, `substack`, `reddit` |

Tier 1 and the Tier-2 sources are load-bearing; Tier 3 corroborates but is never the sole prop under
a tenet. When a number appears in several tiers, cite the highest tier and note corroboration. The
Supabase `score` is a signed impact from −2 to +2 (it maps to the dot scale: ±2 = double dot); use
it as a hint for the dot and for importance, not as a substitute for judgment.

**Dedupe — one home per fact.** The same datapoint often appears on the page, in the Data Tracker,
in Supabase and in a transcript. Keep one copy at its highest tier; cite the `SB <id>` if the kept
copy came from Supabase.

**Library vs. Thesis.** The ~10 best per tenet go into the Thesis section. The **complete** deduped
set goes into Data Points, organized by tenet (Step 5). Anything older than ~18 months goes to
**Old**.

**Ordering.** Within each tenet or sub-tenet, newest first. Weight shows through the source tag and
the Step 4 score, not by re-sorting.

**Bullet format** (Bobby's global data-point format; one line each):

`🟢🟢 **2026-06-24** | Source: SemiAnalysis | **AMZN incremental AEC share 70% → 50%** (F4/26 → F4/27) — [≤20-word sizing context] (SB 2988)`

- Dot first, per the dot scale. No dot = mixed. Red dots mark evidence against the tenet so the bear
  case pops on a skim; no separate ⚠ marker.
- **Bold the date** and **bold the load-bearing figure** (units, ASP, %, $, share).
- **Source** names the *primary* source, never the sell-side conduit that forwarded it:
  `Mgmt (IR meeting)`, `Mgmt (Q2 earnings)`, `Mgmt (MS TMT conf)`, `Mgmt (Analyst Day 2026)`,
  `Cleveland`, `SemiAnalysis`, `Sell-side (UBS)`, `X/@handle`.
- Close with the trace when there is one: `(SB <id>)` for a Supabase row, the passage marker for a
  Quartr figure (`QR.2.77`).
- Size every point: customer → % of revenue; volume growth → base and ASP.

**Quantitative first.** A quantified point beats an unquantified one against the ~10 cap.
Qualitative points stay where they carry real signal (a strategy shift, a competitive tell, a tone
change). For forward tenets, build bottoms-up math (volume × price, share × TAM, attach × units × ASP)
from corpus pieces, label it a derived estimate, and compare it with consensus 1-3 years out where
one exists.

---

## Step 4 — Conviction (per tenet and overall)

Rate **each tenet 1-10** and the **overall thesis 1-10**: Bobby's belief in the claim, scored from
the balance and weight of evidence under the Step 3 confidence stack. A tenet confirmed by
management in meetings (Tier 1) and corroborated by primary diligence (Tier 2) earns a higher number
than one propped mainly by sell-side/X, all else equal; contradicting evidence pulls it down. It is
judgment, not a formula, but a tenet leaning only on thin Tier-3 support should not read 9/10.

The **overall** is a weighted read: a broken *load-bearing* tenet drags it; it is not a simple
average. Add one line on how you got there, and state the **conditional band** ("8/10; 9 with
confirmed Oracle ZFO breadth, 6 if concentration re-accelerates").

---

## Step 5 — Output structure (the Revised page)

Follow `references/template-structure.md` exactly: section order, `<toggle heading="h2">` /
`<toggle>` syntax, and the skeleton. Section order:

```
Glossary → Business Description → What Matters → Thesis → Questions → Data Points → Earnings →
Valuation → Metrics and Disclosures → Data Sources → Contacts → Old → footer
```

The whole thesis should be legible in ten seconds from the Summary Pitch plus the conviction table.

- **Glossary** — every acronym, industry term and competitor shorthand on the page; also expand the
  load-bearing ones inline at first use.
- **Thesis** holds only: Summary Pitch → Conviction Summary → one toggle per tenet → Risks / What
  Would Change Our Mind. Never route recovered material into it.
  - **Summary Pitch** is claim-plus-math, organized by driver: each line carries the conclusion and
    the arithmetic (valuation bridge, TAM/units × ASP build, floor/ceiling). Lead with the number.
    Close with **Net: [stance], conviction X/10** and the conditional band.
  - **Tenet toggles** are titled `Tenet N — [full-sentence falsifiable stance] — Conviction X/10`;
    the headers alone should tell the thesis. Split a tenet into **sub-tenet sub-toggles** whenever it
    has distinct components: one per customer for a customer-exposure tenet (with % of revenue in the
    sub-toggle title), one per fab, product or region otherwise. Each sub-toggle holds its own
    newest-first bullets. Simple tenets can hold bullets directly.
  - **Every tenet ends with an Investment read**: the one-to-two-sentence so-what. It's the
    highest-value line in each tenet; never skip it.
- **Data Points** — the comprehensive deduped library, **one toggle per tenet** (matching the Thesis
  tenets) plus a final **Other / Unmapped** toggle for live points that don't map cleanly. A point
  bearing on two tenets gets one home, under the tenet it most load-bears. Collapse any
  parallel/duplicate structures from the source page into this one library.
- **Business Description, What Matters, Questions, Valuation, Metrics and Disclosures, Data
  Sources, Contacts** — cleaned from the working page plus corpus. Descriptive, competitive, product
  and diligence material goes to Business Description sub-toggles. Questions are reorganized into
  the standard sections, with an **Answered** toggle.
- **Earnings** — carry the last ~18 months of quarter toggles over from the source page as they are
  (they're produced by earnings-review / earnings-preview); older quarters go to Old.
- **Data Sources → Run inputs** — Supabase row counts and windows (subject and each competitor),
  Quartr docs used, Analyst Day date, any failed docs or unresolved IDs.
- **Old** — everything >18 months or superseded, preserved and not re-polished.
- **Completeness pass** — before publishing, diff against the source page and re-home anything live
  that's missing rather than dropping it.

---

## Step 6 — Deliver (chat + Notion)

**Chat.** Post the synthesis inline so Bobby can read it immediately: Summary Pitch, conviction
table, per-tenet stances with their top bullets and Investment read, and a one-line Data Points summary.

**Notion.** Create a new **`[TICKER] Thesis - Revised`** page as a **sibling of the source thesis
page** (same parent), rendered from the template. If a Revised page already exists, create the new
one beside it, titled `[TICKER] Thesis - Revised (YYYY-MM-DD)`, and leave both the source and the
prior Revised page untouched. Add the footer. Share the URL in chat.

A full Revised page runs ~150k characters (the Data Points library alone ~100k), too big for one
create call. Create the page with a `DPPLACEHOLDER` paragraph inside Data Points, then fill it with
`update_content`, one tenet toggle per call (replace the placeholder with the toggle plus a new
placeholder; the last call removes it). Then fetch once and check: section order, no placeholder,
the bullet count matches the library, `$` figures render as text, and the footer is present.

**Context budget.** On heavily covered names the corpus runs 1,000+ datapoints. Where subagents are
available, ingest the Notion page plus call notes, the Quartr pull and the Analyst Day in parallel
subagents that each write a compact `date | tier | source | text` file, and build the full Data
Points library in a subagent from those files. Keep the tenet proposal, the curated Thesis section
and the conviction calls in the main thread, since that is where judgment lives.

Never overwrite or edit the source thesis page. This skill also never writes to Supabase; it only
reads.

---

## Notes & edge cases

- **The confirmation checkpoint is mandatory.** Never synthesize against tenets Bobby hasn't confirmed.
- **Read every call-note tab.** The highest-weight evidence lives in the nested call pages.
- **Supabase is corpus, not truth.** Rows were filtered by the digests, but some are mis-filed under
  the wrong company. If a row reads like another company's facts, leave it out and list its
  `SB <id>` under Old as a likely mis-file.
- **Primary-source attribution.** Credit the underlying source, never the sell-side sender.
- **Contradicting evidence stays.** A thesis with the bear case stripped out is useless.
- **Flag high-conviction, thin-support tenets.** That's where the book is most exposed.
- **Quartr dates.** Trust document metadata over dates in answer prose.
- **Brevity.** Soft cap ~10 points per tenet in Thesis, ≤20-word context per bullet. When in doubt, cut.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
