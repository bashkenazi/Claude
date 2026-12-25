---
name: company-checklist
description: Company checklist for Bobby Ashkenazi (SRS). Grades any covered company against the 52-item standard checklist on the Bobby Tech Daily Stocks tab (14 sections, v3 from the LSCC and QLYS pilots), writes 1-2 answer bullets and a status for every item, works out what is missing, and flags what is still required for an initiation. Default input is what we already have on the Stocks tab for the company; it can also take a PDF or Notion pages as evidence, audit an analyst's Notion idea page against the same list, and run what's missing by reading the gaps and running the right skills. Use whenever Bobby asks what we have or have not done on a stock, for a checklist, gap check, initiation readiness, to audit or grade an analyst's idea page, or to run what's missing, even if he does not say checklist.
user-invocable: true
argument-hint: "[fill | audit | run-missing] TICKER [PDF path or Notion link]"
---

# Company checklist

One list, three jobs: **fill** the checklist for a company, **audit** an analyst's idea page against
it, and **run what's missing**. The list is Bobby's standard checklist as shown on the Bobby Tech
Daily Stocks tab (Summary, Standard checklist), built from his Notion Checklist page, his skills and
the SRS Analyst Guidelines.

## Step 0: references, feedback, precedence

**Fixed references.** Use these; never reconstruct them from memory.

| What | Where |
|---|---|
| Checklist definition | Bobby Tech Daily artifact `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`, file `stk/checklist.json` |
| Company answers | same artifact, database doc `stock_std/KEY`; companies on the standard page in `stock_std/_index` |
| Stocks tab link | claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc (Stocks, ticker, Summary) |
| Universe (Company, Ticker, Sector, Tier) | Companies DB, data source `collection://dafc595f-4910-83ae-854b-87195fe454aa`, the only universe source |
| Feedback page | OpenClaw Agent Feedback, Notion `576c595f491082d689e581151461103e` |
| Notion output parent | Anthropic Output, Notion `2d0c595f4910838a82bf0110e2694937` |
| Analyst standard (audit) | SRS Analyst Guidelines - New Checklist, Notion `a73c595f4910836f9fd4018facac09d7` |
| Bobby's checklist source | Notion Checklist `538c595f491083b7bc9001a9372f0689` |

Load the tools in one ToolSearch batch at the start: `mcp__claude-artifacts__read_file`, `db_get`,
`db_list`, `db_write_files`, `db_write`, `mcp__Notion__notion-fetch`, `notion-search`,
`notion-create-pages`, `mcp__Canary_Data__accounting_and_disclosure`, `fraud_and_malfeasance`,
`management_background`.

**Feedback first, every run.** Fetch the feedback page once (it is large: save it and grep). Read the
toggle Global Feedback to be read by every agent (date format, readability, sourcing) and this
skill's toggle, Company Checklist Feedback. If that toggle does not exist, say so in Inputs and go on.
A feedback rule dated after this file overrides it for layout, wording and retrieval.

**Precedence.** Bobby in the current conversation, then dated Named Overrides at the end of this
file, then the feedback toggles, then this file. Feedback cannot change the status definitions,
the initiation gate or the save contract below; if a toggle tries to, report the conflict in Inputs
and keep this file until Bobby makes it a named override.

**Token estimate.** Keep a running tally from the moment the skill loads: tool calls (N), plus
subagents' counts; in = tool results and file reads at characters / 4 for prose, / 3 for tables,
JSON or number-dense text; out = everything written. Always label it est.

**One turn, end to end.** Fill and audit run to the end without stopping. The only deliberate stop
is the run-what's-missing plan, and only when Bobby has not already said run or go.

## The checklist and where answers live

- Definition: file `stk/checklist.json` in the **Bobby Tech Daily** artifact
  (slug `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`). Read it live with `read_file` every run; it holds the
  sections, each item's `id`, `item`, `q` (what a full answer covers), `how` (where the answer comes
  from), `who` (C = Claude can do it, B = Bobby's judgment, H = needs a person), `lvl`, `req`, and
  `merged` (retired ids and the item that replaced each). The page and this skill must agree, so
  never work from a remembered copy.
- Answers: database doc `stock_std/KEY` in the same artifact, field `check`, one entry per item id:

```json
"b2": {"s": "done", "a": ["<b>3Q26 revenue $291.0M (+118% y/y)</b>: ...", "Greater China <b>56%</b> ..."],
       "n": "Init · Business; filings", "d": "2026-12-23", "t": "biz"}
```

  `s` status, `a` 1-2 answer bullets (call lists: one bullet per call), `n` short source note, `d` date of the evidence, `t` the
  Stocks-page tab where the detail sits (sum, th, biz, ind, num, mgmt, ins). Optional
  `check_sum.SECTIONKEY`: 1-2 lines shown at the top of that section.
- Helper: `scripts/checklist.py` (score, fold, validate). Save the checklist and doc to the
  scratchpad, then run it with `python3 -I`.

## Checklist v3 rules (Bobby, 2026-12-24)

These apply in fill and audit and override older wording above.

- **Removed:** the Thesis and work plan section (w1-w7) and the Primary diligence section (d1-d6).
  Their calls and data items moved to Calls and data. Management no longer has a calendar item (n7);
  catalysts live only on Summary. Industry and growth drivers has only three items.
- **Industry and growth drivers:** i2 bottom-up TAM with industry data; i4 industry data with market
  shares (only if we have such data, else todo with what to get); i8 supply-demand model only if one
  exists (n/a otherwise, never todo).
- **Calls and data (new section `calls`):** search all four call-notes databases on every run:
  BA Master Call Notes `collection://094c595f-4910-8365-8067-87cc8550c3a0`,
  Poojan Call Notes `collection://5b59458c-17fb-419b-a090-21f85265a2e1`,
  Adish Call Notes `collection://42ac595f-4910-8055-9745-000b01dbfe32`,
  Rebecca (RC) Call Notes `collection://32ec595f-4910-8067-9925-000be213591f`
  (match the ticker and company name in the title, the company or ticker field and key takeaways).
  - a1 analyst calls (sell-side, Tech Specialist), a2 expert calls, a3 management calls, a5 calls with
    a former or current holder. One bullet per call, newest first:
    `<b>YYYY-MM-DD</b> · Name (role or firm, network) · attended: Analyst · note link`.
    Attended = the Participants field; if empty, the owner of the database (Bobby, Poojan, Adish or
    Rebecca). Classify by Category / Participant / title (Expert Call, Sellside, Mgmt). An internal
    review between our own analysts is not a call.
  - a4 data and data science: every dataset we hold on the name, with counts: Supabase datapoints by
    source_type and date range, Visible Alpha KPIs, FactSet, alt data (or "no alt data, meta-altdata
    not run").
  - Section summary: `N analyst · N expert · N management calls` (the page computes it from the dated
    bullets, so keep the date first and bold).
- **Model and numbers:** q1 analyst responsible and SRS model grade (Bobby types the analyst on the
  page, stored at `stock_owner/KEY`; find and grade the model with `references/model-grade.md`);
  q2 quarterly review; q5 our numbers vs the Street (revenue and EPS, next two years, % gap);
  q6 estimate revisions over time (FactSet NTM revenue and EPS consensus, change over 3, 6, 12 months);
  q9 liquidity = 3-month ADV (FactSet daily volume × price, USD) vs the $75mm bar, with the multiple;
  q8 valuation and risk/reward only from the quarterly-review cases (multiples, upside, downside,
  reward to risk); an initiation's own bull/base/bear does not count, so q8 is todo until the cases exist.
- **Page behaviour (for reference):** section headers are larger, sections can be reordered, and a
  multi-select filter shows Done / Partial / Need to do / n/a rows (need to do includes hum).

## Pick the mode

| Bobby says | Mode | Writes to the Stocks tab |
|---|---|---|
| checklist / what have we done / gaps / is X ready to initiate, with a ticker | fill | yes |
| same, plus a PDF or Notion link for the company | fill, with that as extra evidence | yes |
| audit / grade / review an analyst's idea page (a Notion link, or a name plus ticker) | audit | no; publishes to Anthropic Output |
| run what's missing / close the gaps / Run what's missing button | run-missing | yes, after the runs |

Several tickers: run fill for each, then give one table (ticker, % complete, initiation ready,
top gaps). If the ticker has no `stock_std` doc, grade it anyway and ask before creating the doc and
adding it to `stock_std/_index` (that switches its Stocks page to the standard layout).

## Fill

1. **Load.** `read_file stk/checklist.json`; `db_get stock_std/KEY` (as_file). Run
   `checklist.py score` for the current state, and `checklist.py fold` so retired ids (the `merged`
   map) are folded into the items that replaced them.
2. **Gather evidence** from the sources in `references/sources.md`: the Stocks tab collections
   first, then any PDF or Notion pages Bobby gave, then the outside sources named there for items
   the page does not cover. Grade items in parallel by section where the evidence is large.
3. **Grade every item.** Re-grade items already marked done too: an answer goes stale.

| Status | When |
|---|---|
| done | a specific answer covering what `q` asks, with a dated source; quarterly items reflect the latest reported quarter, others are within 12 months |
| part | some answer, but a part of `q` is missing, the evidence is stale, or it rests on one weak source; the bullet says what is missing |
| todo | nothing found; the bullet says what to run or ask (e.g. Not run. Run operating-comps.) |
| hum | `who` is H and there is no dated record of the call or meeting; the bullet names who to call |
| na | the item does not apply (cycle section for a non-cyclical, no analyst day in 3 years); the bullet gives the reason |

4. **Write the answers.** Each bullet is the answer, not a description of the work: numbers in
   `<b>`, dates as YYYY-MM-DD, 40 words or fewer, only `<b>`, `<i>`, `<br>` tags plus
   `<a href="https://...">note</a>` links to call notes (the page strips the rest). Example:

   Item: Customer concentration and sector exposure
   Bullet: Top customer <b>~12%</b> of FY25 revenue; distribution <b>81%</b> of 3Q26. Greater China <b>56%</b>.

   Write `check_sum` for each section: one line on what we have and the biggest gap (the page adds its
   own second line for some sections, from the data it holds).
5. **Validate.** `checklist.py validate --check new.json`. Fix every error.
6. **Save.** Before the first write by this skill on a company, copy the existing `check` into
   `check_prev`. Then merge into `stock_std/KEY` with `ifVersion` from your read: write the JSON to a
   file in the working directory (not /tmp), send it with `db_write_files` op `merge`, and delete the
   file after. The payload holds `check` (all 52 items), `check_sum`, `check_run` (`{date, mode, sources, pct, counts, gaps,
   init_missing}`) and each retired id set to `{"__delete__": true}` inside `check`, so the page shows
   what you graded rather than an older merged entry. On a version conflict, read again, re-apply
   and retry once.
7. **Report** in chat using the template below (callouts first, Inputs and the token footer last), with the Stocks tab link
   (claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc, then Stocks, the ticker, Summary).

## Required for an initiation

`checklist.py` holds the gate. **Required** (an initiation is not ready until each is done or n/a):
q2 quarterly review (marked `req` on the page), q5 our numbers vs Street, q8 valuation and
risk/reward from the QR cases, s1 the 1-3 variables, s3 bull and bear debate, c5 operating comps,
a1 sell-side analyst calls, a3 management or IR call, i4 industry data with market shares.
**Expected** in the initiation output: o1 insider selling, s2 annotated chart, q1 model grade,
q6 revision history, q9 liquidity, n2 guidance record, i2 bottom-up TAM, a2 expert calls, a4 data
we hold, b1 how it makes money, r1 biggest risks. Any item with `req: 1` in `checklist.json` is also required.
Source: SRS Analyst Guidelines sections 1, 6 and 7.

## Audit

Follow `references/audit.md`. Grade only what the analyst's page and its sub-pages contain and lead
with the core position standard. Publish the report as a page under Anthropic Output and give the
link with a short summary in chat. Do not write to the Stocks tab or the analyst's page.

## Run what's missing

1. Run fill first if `check_run.date` is missing or older than 7 days, so the gaps are current.
2. Map gaps to skills with `references/run-missing.md`, required-for-initiation gaps first, grouped
   so each skill runs once.
3. Show the plan (skill, items it closes, required yes/no) and ask once, unless Bobby said run or go,
   or it came from the button. Items only a person can close go on a to-do list, not into a run.
4. Run the skills in the order the reference gives, independent ones through up to 3 parallel
   subagents, each told to invoke the named skill on the ticker and return what it wrote.
5. Re-run fill and report what moved: items that changed status, the new %, and what is still open.

## Report template

```
# [TICKER] checklist · [pct]% complete · [date]
Initiation: [ready / not ready: N required items open]. [One sentence on the biggest gap.]
✓ [done] done · ◐ [part] partial · ○ [todo] to do · 👤 [hum] need a person · – [na] n/a

## Required for initiation still open
| Item | Status | What closes it |

## Biggest gaps by section
- [Section] [done]/[total]: [gap], [gap]

## Run what's missing would run
[skill (items)], [skill (items)]. People to call: [items].

## Inputs
Read: [references and sources used]. Failed: [any that did not load]. Feedback: [toggles read;
rule conflicts, or none].

Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)
```

Lead with 1-3 callouts after the Initiation line when the run moved something material (an item
that went from done to partial, a new red flag, a required item closed), each with a green or red
dot. Keep the chat report to this; the full 52 answers are on the Stocks tab. The footer is also
the last line of the chat reply.

## Named Overrides

- Bobby, 2026-12-24: checklist v3 (see Checklist v3 rules): remove thesis/work plan and primary
  diligence; add Calls and data from the four call-notes databases (date, who, who attended); model
  grade with analyst responsible; valuation only from QR cases; liquidity as 3-month ADV vs $75mm;
  no management calendar item; industry = bottom-up TAM, share data, supply-demand only.
