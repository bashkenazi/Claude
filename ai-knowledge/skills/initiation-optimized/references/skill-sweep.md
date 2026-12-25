# Skill sweep: run every relevant company skill that has not been done

A deep dive runs every one of Bobby's company-level skills that applies to the company and has not already been
done (or is out of date). Work already done is reused, not rebuilt. Bobby can opt out of the whole sweep ("deep
dive, no sweep") or of single skills ("skip quarterly review").

## 1. Inventory (Step 1, coordinator)

For each skill below, check whether its output exists and is fresh, using the "Done if" column. Record one line
per skill in `<run>/sweep.md`: `skill | status (fresh: reuse / stale: run / missing: run / not relevant / blocked) |
where the existing output lives | why`. Put the run list in the Step 0 plan.

Places to look:
- **Notion Anthropic Output** (`2d0c595f4910838a82bf0110e2694937`):
  `notion-search` the ticker and the company name; titles carry the skill and date.
- **Bobby Tech Daily** (ArtifactData, `https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc`): `ArtifactData get` with
  `out_dir` for collections `stock_deep`, `qr_model`, `insider_selling`, `questions`, `meta_thesis`, doc id = the
  Stocks key.
- **Artifacts:** `list_artifacts` query "Operating comps" / the industry name for operating-comps and
  industry-cycle pages.

## 2. The skills

Invoke each with the Skill tool under the name the session lists (`anthropic-skills:<name>` or
`bobby-ashkenazi:<name>`).

### Phase A: launch in Step 3, right after the research workers

| Skill | Relevant when | Done if | Notes |
|---|---|---|---|
| earnings-review | Always (reported company) | An Anthropic Output page `… (TICKER) — <latest reported quarter> Earnings Review` exists | Latest reported quarter only |
| print-tables | Always (reported company) | Print tables for the latest reported quarter exist in Notion | Skip if earnings-review this run already built them |
| quarterly-review | Always (VA covers the company) | Tech Daily `qr_model` doc for the ticker includes the latest reported quarter | Cloud sessions use the `va_company_data` route in that skill; Excel and PDF go to Bobby with `SendUserFile` |
| analyst-day | Investor/analyst day in the last 24 months | An Anthropic Output analyst-day page for that event exists | management-prep (Phase B) reuses this page instead of re-running it |
| operating-comps | Always | The company's peer group is a tab on the operating-comps artifact, built or refreshed in the last 90 days | Use the W7 peer set |
| meta-numbers | Always | `META Agents · Numbers — TICKER` page or the `meta_thesis` numbers block dated within 14 days | |
| meta-street | Always | `META Agents · Street — TICKER` page or the `meta_thesis` street block dated within 14 days | |
| meta-technicals | Always | `meta_thesis` technicals block dated within 7 days | |
| meta-readthrough | Always | A read-through map for the ticker within 90 days | Customers, suppliers, competitors |
| meta-altdata | Any alt dataset covers the company or its key market | An alt-data page covering the ticker within 30 days | Ticker mode only |
| insider-selling | US filer (Form 4s) | Tech Daily `insider_selling` doc for the ticker within 30 days | |
| industry-cycle | The company sits in a cyclical industry (memory, HDD, semicap, optical, substrates, MLCC, …) | A dashboard for that industry set within 90 days | Peer set from W7 grouped by industry |
| supply-demand | A model for its industry is in Bobby's Supply Demand Models folder (DRAM, NAND, HBM, ABF, MLCC, CCL, copper foil, Taiwan supply chain) | The Tech Daily `sd/` page is newer than the model file | Needs the OneDrive folder on Bobby's PC; in a cloud session log it as blocked |

### Phase B: after Step 5 publish (they build on the deep dive's findings)

| Skill | Relevant when | Done if | Notes |
|---|---|---|---|
| management-prep | Always | A page dated after the latest earnings call exists | Pass the 2-4 key variables from Step 4; reuse the Phase A analyst-day page |
| meeting-prep | Always | Never "done": update the ticker's `questions` list | Feed it the debate, key variables and key questions; it keeps existing items |
| elevator-pitch | Always | Never "done": rewrite after every deep dive | Uses the new initiation tabs |
| thesis-builder | A `[TICKER] Thesis` page exists | A `Thesis - Revised` page newer than the latest earnings call exists | Pass the deep dive's tenets and competitor set as pre-supplied, plus the run folder, so it runs without stopping (`thesis-conviction.md` §7). Never edits the source page |
| notion-cleaner | No thesis page exists | n/a | Creates `[TICKER] Thesis` from the initiation content (append mode) |
| meta-thesis-owner | Portfolio name | n/a | Hands it the new datapoints and any tenet the deep dive challenges |
| thesis-watch | Always for portfolio and Tier 1 names; Tier 2 when Bobby asks | Never "done": update | Pass the key variables, key questions and our-vs-street gaps; it turns them into watched claims with metric, threshold and source |

### Read only: universe-level outputs, never re-run for one ticker

Read the latest output and pull the ticker's line into `<run>/numbers/screens.md`: consensus-revisions (4-week
revisions), comps-screen (screens it hit), meta-short-screen (score and rank), thirteenf-tracker (tracked funds
buying or selling; Tech Daily `13f/data.json`), corporate-access (last and next management contact,
`ca_snapshot`), meta-macro (the subsector call), the stock signals backtest (`li/bt.json`) and leading indicators
(`li/data.json`) on Tech Daily (`references/our-view.md` §3). If an output is missing, note it; do not run the universe skill.

### Already covered by the research workers

alphasense-expert-calls (W3), tech-email-digest-new (W4), semianalysis-digest (W5), twitter-digest (W6),
earnings-transcript-digest (W1), sellside-folder-digest (W2: OneDrive Daily Research), research-folder-digest and
analyst-folder-extractor (W4), bwg-digest (W3, via `srs_documents`), meta-call-notes (Step 1 call notes). Do not run these separately.

## 3. Launching

One background `general-purpose` Agent per skill to run, at most six at once (start earnings-review and
quarterly-review first; they take longest). Prompt:

> Use the Skill tool to invoke `<skill>` for `<TICKER>` (`<company>`)<, args>. This is a sub-step of a deep dive
> run: follow the skill in full, including where it publishes, but do not print its own run-cost line. Context:
> `<run folder>`, window `<start>`–`<end>`, peers `<…>`<, key variables `<…>` for Phase B>. Write
> `<run>/sweep/<skill>.md`: where the output was published (link or route), 3-6 key findings with numbers and
> sources, gaps, and a token estimate. Return at most 200 words.

If a skill fails or is blocked (missing connector, no browser, no OneDrive), log the reason in `sweep.md` and the
Reading Tracker; never retry more than once.

## 4. Using the results

- Step 4 reads `sweep/*.md` with the notes files. QR and earnings-review feed the guidance and surprise tables;
  meta-numbers and meta-street feed key variables and the debate; analyst-day feeds long-term targets; operating-comps
  and industry-cycle feed Competition and End Market; insider-selling, meta-technicals and the screens feed Holders and
  Technicals; meta-readthrough and meta-altdata feed Inflections. Cite them like any other source.
- Add one Reading Tracker row per skill: category `Skill sweep`, source = skill name, status `Ran: <link>`,
  `Reused (<date>): <link>`, `Not relevant: <why>` or `Not available: <why>`.
- The final reply lists skills run, reused and skipped, with links.
