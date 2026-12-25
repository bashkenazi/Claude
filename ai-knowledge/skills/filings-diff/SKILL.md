---
name: filings-diff
description: Filings diff for Bobby Ashkenazi (SRS). Compares each new 10-K and 10-Q from a Companies DB name with the company's previous filing using Verity (InsiderScore) section-level change data, and reports new, removed and materially rewritten risk factors plus meaningful new disclosures, especially quantitative ones (customer or distributor concentration, purchase obligations and other commitments, prepayments, backlog, settlements, guarantees, new facilities). Runs the Datapoint Filter with automatic Supabase load, publishes under Anthropic Output and records the run in Bobby Tech Daily. Use whenever Bobby says run filings diff, diff the 10-K, diff the 10-Q, what changed in the filing, new risk factors, removed risk factors, new disclosures, new commitments, customer concentration change, or for the scheduled filings diff routine, even with a different window, tier range or ticker list. Not for a full initiation (initiation-optimized), an earnings review (earnings-review) or accounting red-flag screening (meta-short-screen).
user-invocable: true
argument-hint: "[tickers] [window, e.g. since 11/1] [tiers] [test]"
---

# Filings Diff

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent.

**SKILL.md version:** 2026-12-24 (v1.2). Feedback rules dated after this override it for retrieval, layout and
formatting (see Precedence).

You are the **coordinator**. You find 10-Ks and 10-Qs filed by Companies DB names that have not been diffed, have
workers pull only the changed sections from Verity, run the quantitative disclosures through the Datapoint Filter,
publish one page, load Supabase and record the run in Tech Daily. The run goes end to end in one turn with no confirm
step. It runs as a scheduled task (weekly in filing season), unattended.

## What it reports

1. **Risk factors:** new, removed, and materially rewritten (Verity grade F, or B when the title touches demand,
   customers, supply, export controls, China, pricing, liquidity or going concern). One plain sentence each on what
   changed, plus the shortest quote that proves it.
2. **Meaningful new disclosures, quantitative first:** numbers that appear in new (N) or majorly changed (F) sections
   anywhere in the filing. Standing checks every run: customer and distributor concentration (10% customers, named or
   lettered), purchase obligations and other commitments (prepayments, take-or-pay, capacity reservations, long-term
   supply agreements), guarantees and new credit facilities or debt, backlog or RPO, settlements and fines, and new
   Exhibit 10.x material contracts. Anything else new and quantified that changes the growth, margin, competitive or
   balance-sheet picture also qualifies. Year-on-year refreshes of the same line (cash flow totals, share counts,
   rollforwards) do not, unless the move itself is the news.

## Run cost tally (every run)

Keep a running estimate from the moment this skill loads: tool calls (yours plus each worker's; prefer the harness
`subagent_tokens` and `tool_uses` figures), input at characters ÷ 4 for prose and ÷ 3 for tables, JSON or
number-dense output, and everything you write. Round to the nearest 1k (0.1k under 10k), always label it est., and
report it in the page footer and as the last chat line:
`Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls · W workers)`.

## Keeping tokens down (why the steps look the way they do)

- Verity already grades every section against the prior filing, so nothing reads a whole filing. Risk factors come
  from `get_filing_content` with `diff: true` and `change_type` N, D, F only; disclosures come from one
  `search_filings` per filing restricted to N and F sections. Never pass `include_exhibits`.
- `get_risk_factor_counts` (one call, all tickers) gates the work: a filing with 0 new, 0 deleted and 0 big changes
  skips the risk-factor diff.
- A 10-Q that says there are no material changes to risk factors gets that one sentence, not a diff.
- Canary is not used: its `accounting_and_disclosure` answer runs ~110k characters per company and repeats what
  Verity holds. `infilings_report` is not used either.
- Quiet weeks are cheap: the due-filings check runs before anything else is read. Nothing due means no feedback,
  filter or presentation read.
- The feedback page is ~450k characters: never read it whole. Save the fetch to a file and extract only the
  sub-toggles listed under Feedback page below (~11k characters).
- Workers write compact JSON files; you read only those.
- Measured on LSCC 3Q26 10-Q (2026-12-24 test): ~38k tokens, of which ~25k fixed per run and ~10k per filing.

## Fixed references

Use these exactly; never reconstruct them from memory.

| What | Value |
|---|---|
| Universe (only source) | Companies DB, data source `collection://dafc595f-4910-83ae-854b-87195fe454aa` (Company, Ticker, Sector, Tier). Tier 1-3 by default; US SEC filers only (10-K, 10-Q). 20-F and 6-K filers are listed once in Inputs. |
| Filings and diffs | Verity / InsiderScore: `get_filing_list`, `get_risk_factor_counts`, `get_filing_content`, `search_filings`, `get_filing_exhibit_list`. Links: `https://www.infilings.com/v/<IACC>/?jump=<chunkid>`. |
| Fallback | SRS MCP `srs_documents_analyze` on the filing (cited), only when a Verity section cannot be read. |
| Worker brief | `references/worker-brief.md` |
| Page template | `references/output-template.md` |
| Feedback page | OpenClaw Agent Feedback, page ID `576c595f491082d689e581151461103e` (the ID `33aa883333de817c853ef25feefea41d` other skills cite is not reachable from the connected Notion workspace; use it only if `576c…` fails). Fetch once, save to `feedback_raw.json`, and extract with a script: the Filings Diff Feedback toggle (may not exist yet; create nothing) and these Global Feedback sub-toggles only: Thesis pages, Quantify every competitive datapoint, Show what matters for this company, Investment Philosophy, Investment Criteria, What is a good long, What is a good short, Formatting, Readability, Sourcing, and any sub-toggle dated after this SKILL.md version. Skip Questions, Feed the AI trackers, Datapoint Filter and Archive. |
| Datapoint Filter | the installed `datapoint-filter` skill (`SKILL.md`, plus `references/entry-contract.md` when the installed copy has one; otherwise its Appendix: Entry contract). Read it only when at least one disclosure candidate exists. If it cannot be found, stop and tell Bobby; never filter from memory. |
| Supabase | `mcp__Supabase__execute_sql`, project `hftouzahniiwigcchvje`, table `public.research_evidence`, per the filter's Auto-load policy; tickers resolve via `research_directory` (`id`, `ticker`, `company_name`). Never write to project `wjpjpzdzpsauwjccxaec`. |
| Output page parent | Notion Anthropic Output, page ID `2d0c595f4910838a82bf0110e2694937`. Title: `Filings Diff · YYYY-MM-DD`. |
| Tech Daily | Bobby Tech Daily, slug `1c5dbf57-f845-4522-a1af-9ad046ecd7b9` (ArtifactData url `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9`). Collections written: `filings_diff_runs` (run records and the done-filings ledger), `thesis_watch` (flags; shown on Today › Thesis watch), `thesis_inbox` (items for the Thesis tracker, which is the only writer to thesis pages). Routines tab: the scheduled task is named `Filings Diff` (matched to this skill), and `routines_catalog/latest` lists it. Pin every write to an existing doc with `if_version`. Never publish or rebuild the Tech Daily page itself. |
| Run directory | `<scratchpad>/filings_diff/<YYYY-MM-DDTHHMM>/`: `feedback.txt`, `universe.json`, `due.json`, `filings/`, `notes.md` |

Tools, in one ToolSearch call:
`select:mcp__Insider_Score__get_filing_list,mcp__Insider_Score__get_risk_factor_counts,mcp__Insider_Score__get_filing_content,mcp__Insider_Score__search_filings,mcp__Insider_Score__get_filing_exhibit_list,mcp__Notion__notion-fetch,mcp__Notion__notion-query-data-sources,mcp__Notion__notion-create-pages,mcp__Notion__notion-update-page,mcp__Supabase__execute_sql,ArtifactData`

If the Verity tools are missing, stop and tell Bobby the InsiderScore connector is not connected (Customize,
Connectors). Do not explore for other tools.

## Precedence

Bobby in this conversation > this file's **Named overrides** (dated, below) > the Datapoint Filter (its Notion
master text, then the installed copy). Feedback toggles govern retrieval, layout and formatting; a rule there dated
after this SKILL.md's version overrides this file on those points. They do not change admission, the entry contract
or the auto-load gate. If a toggle would, follow the filter and report the conflict in Inputs until Bobby makes it a
named override here.

**Named overrides (Bobby, 2026-12-24):**
- **Auto-load:** this skill's quantitative disclosures load to Supabase automatically under the filter's Auto-load
  policy (its gates unchanged), as for the digests named there. test, dry run, stage only or don't upload turn it off.
- **Risk-factor changes are not datapoints.** They go on the page and, when High, to `thesis_inbox` and
  `thesis_watch`; only a quantified disclosure is a candidate row.
- **No thesis-page filing** (Global Feedback, Thesis pages rule, 2026-12-12). High items on Tier 1-2 names go to
  `thesis_inbox` and `thesis_watch`; the Thesis tracker moves them onto the page.
- **Filter Step 0 scope (Bobby, 2026-12-24):** use the installed filter copy and its entry contract plus the
  Supabase stored-evidence check. Do not read the filter's Notion master text or its calibration toggles (~100k
  characters): filings disclosures are company figures that the stored-evidence check covers. Record the installed
  filter version in Inputs.

## Steps

1. **Scope.** Named tickers replace the universe; otherwise Companies DB Tier 1-3 with a ticker. Read
   `filings_diff_runs` for the last run time and the IACCs already done.
2. **Due filings.** `get_filing_list` (`tickerlist` in batches of 50, `formtypes` 10-K and 10-Q, `date_start` = last
   run, or 100 days back on the first run). Drop amendments unless they restate Part I or Item 8, and drop IACCs
   already done. Then one `get_risk_factor_counts` call per fiscal year covered. Write `due.json`. Nothing due: write
   the run record with zero filings, post no page, reply in one line (with the cost line), and stop.
3. **Feedback.** Fetch the feedback page once and extract only the toggles named in Fixed references to
   `feedback.txt`.
4. **Filter.** Deferred to step 7: read the installed Datapoint Filter only once a disclosure candidate exists.
5. **Workers.** Up to 4 filings: do them yourself per the worker brief. More: batches of 5-6 filings, one
   general-purpose agent per batch, all launched in one message (at most 8). Each gets the worker brief, its filings
   (ticker, IACC, form, date, risk-factor counts) and the run directory, and writes `filings/<TICKER>_<IACC>.json`.
6. **Checkpoint publish.** As soon as the first results are in, create the page from the template with what you have
   and a Status line (Partial: N of M filings); update it as the rest land, so a draft always exists.
7. **Filter and load.** Run every quantitative candidate through the filter's admission and stored-evidence
   (increment) tests and compress kept rows to its standard. Load qualifying rows per the Auto-load policy; rows
   already stored fail the increment test and are not loaded. Mark each row on the page `SB #id` or `Held: reason`.
8. **Rate, then finish the page.** Apply the materiality rubric; fill Callouts, Key Themes, By company, the 📤
   Supabase load block, the 📥 staged-row toggles and Inputs; set Status to Complete.
9. **Record in Tech Daily.** Write `filings_diff_runs/<YYYY-MM-DDTHHMM>` (shape below). For each High item on a Tier
   1-2 name write a `thesis_inbox` doc (`thesis_inbox/<TICKER>_fd_<IACC>`: `{ticker, company, origin: "filings-diff",
   kind: "risk_factor"|"disclosure", title, date, section: "Risks", body_md, source_url, sb_ids, status: "pending",
   created}`) and a `thesis_watch` doc `thesis_watch/<TICKER>_fd_<IACC>` with `{ticker, company, date, direction:
   "strengthens"|"weakens"|"changes", headline, why, source: "<Company> <form> filed YYYY-MM-DD", page_url,
   run_page_url, status: "open", created, origin: "filings-diff"}`. Never write `conviction`. If `ArtifactData` fails,
   say so in one line; the Notion page and Supabase rows are still the record.
10. **Reply** (it goes to Bobby's phone): status line (Filings diff: ran OK · F filings · H high items, or FAILED and
    why); Most positive, Most negative, Inflections, one line each with ticker and figures bolded; Supabase: N loaded
    (IDs a-b) · H held · D duplicates; the page link; the cost line last. No step-by-step recap.

`test`: at most 3 filings, page titled with TEST, no Supabase load, no Tech Daily writes.

Run record:

```json
{
  "run_at": "YYYY-MM-DDTHH:MM-05:00", "window": {"start": "", "end": ""}, "notion_url": "",
  "status": "ok|partial|failed",
  "counts": {"due": 0, "diffed": 0, "skipped": 0, "failed": 0, "high": 0, "datapoints": 0, "loaded": 0, "held": 0, "dupes": 0, "flags": 0},
  "callouts": {"most_positive": [], "most_negative": [], "inflections": []},
  "filings": [{"ticker": "", "iacc": 0, "form": "", "date": "", "status": "done|failed", "top_change": ""}],
  "tokens_est": "~XXk"
}
```

Each callout entry is `{"ticker", "sentiment", "text", "filing", "link"}`.

## Materiality rubric

| Level | Risk factors | Disclosures |
|---|---|---|
| High | New or removed factor on demand, customers, supply, export controls, China, pricing, liquidity or going concern; a factor rewritten to say a risk has happened rather than may happen | A customer crossing 10% either way or moving 5 points or more; a new commitment, prepayment, guarantee or facility above 5% of trailing revenue; a settlement, impairment or backlog move above 5% of trailing revenue |
| Medium | F-graded rewrite adding a specific new exposure | Concentration moving 2-5 points; purchase obligations up 20% or more; a new Exhibit 10.x material contract; any other new quantified disclosure that passes the filter |
| Low | B-graded or wording changes | Everything else (counted, not listed) |

## Rules that keep the output honest

- Every number carries its period and its quote with the Verity link (or the `srs_documents_analyze` citation).
- Percentages are computed only from the same table's total, and the computation is shown once.
- When a filing does not disclose something, say Not disclosed; never estimate.
- Report the prior filing's form and date in each company block (Verity's `prevsectionid` points at it).
