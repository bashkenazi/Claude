---
name: initiation-optimized
description: "Deep dive and initiation on one or more companies for Bobby Ashkenazi (SRS). Reads everything reachable over 9 months (AlphaSense calls and broker notes, BWG, Third Bridge, Tech Specialist, SemiAnalysis, Substacks, Citrini, filings, transcripts, the web) and runs each relevant company skill not yet done (quarterly and earnings review, analyst day, operating comps, META numbers/street/technicals, insider selling, meeting prep, elevator pitch, thesis page). Starts from SRS's own work, sets our numbers against consensus, adds an industry primer and what has moved the stock, rebuilds the 9-month debate, sets 3-6 tenets with 1-10 conviction scores, filters every datapoint and publishes Initiation tabs on the Tech Daily Stocks tab (PDF only when asked). Update mode reads only what is new. Use when Bobby says deep dive (on X), initiate, initiation on X, write up on X, primer on X, update or refresh the deep dive, deep dives on several tickers, or refresh my framework. For one piece or a quick question, use that skill alone."
compatibility: "Required: SRS MCP (alphasense_doc_search, alphasense_genai, alphasense_check, srs_documents, va_company_data, snowflake), FactSet, Microsoft 365 (Outlook folders and newsletters, sent mail, Teams, OneDrive models), Notion, Supabase, Slack, ArtifactData and claude-artifacts read_file (Tech Daily). Browser: Claude in Chrome or the built-in browser, for paywalled sites read with Bobby's own logins (SemiAnalysis, Substack, Citrini, X, AlphaSense web, Visible Alpha). Optional: Canary, InsiderScore. ReportLab and matplotlib only when a PDF is asked for."
user-invocable: true
argument-hint: "[ticker or tickers]"
---

# Deep Dive / Initiation

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

**SKILL.md version:** 2026-12-24 (thesis and conviction from thesis-builder added); conventions as of the 2026-12-12 pass. No feedback rule was folded in, so every dated rule in this skill's feedback toggles counts as newer than this file (see Precedence).

A deep dive means **everything Bobby can reach on the company**, not a sample: every source, **SRS's own work on
the name first** (what we said, when, and how it played out), and every one of his company skills that applies and
has not already been done (`references/skill-sweep.md`). Four things set it apart from a broker initiation: our own
view history, our numbers against consensus, an industry primer for a reader new to the space, and what has
historically moved the stock (`references/our-view.md`). It ends with a **thesis you can act on**: 3-6 tenets, each
with a 1-10 conviction score and its strongest evidence weighted by source tier, and an overall score with a range
(`references/thesis-conviction.md`, adapted from thesis-builder). The tenets organise the findings; they never narrow
what the deep dive reads. Five steps: preflight →
standards and skill inventory → research (parallel workers + Phase A skills) → synthesis (debate, datapoints,
tenets and conviction, report) → publish to Tech Daily, then Phase B skills. Do not skip steps.

It runs end to end in one turn: the Step 0 plan is posted and work starts without waiting. The only stop is a
missing required tool (Step 0 item 5); "refresh my framework" is a separate one-step mode. If context runs short,
publish what is done (see Reading Tracker) rather than pausing.

**Output:** the company's page on the Stocks tab of Bobby Tech Daily (up to fifteen Initiation tabs, including
Thesis & conviction), plus the qualifying
datapoints loaded to Supabase. Build the PDF only when Bobby asks for one (says PDF, print, file, or something to
read offline); then it comes in addition to the Tech Daily tabs, never instead.

**The lookback is 9 months** (270 days back from today) for everything that carries the debate: broker notes,
expert calls, the Tech Specialist and Research folders, SemiAnalysis, Substacks, Citrini, X and trade press.
Filings and transcripts follow the Reading Tracker (latest 10-K, three 10-Qs, eight earnings calls). Bobby can
change the window in his request ("deep dive on X, 12 months"). Supabase evidence is pulled for 12 months
(`references/thesis-conviction.md` §1).

## Conditional loading

```
EVERY CALL:          this file + references/user-framework.md + references/sources.md + references/skill-sweep.md
                     + references/our-view.md + references/thesis-conviction.md
UPDATE MODE:         references/update-mode.md (instead of Steps 2-3 in full)
WORKERS:             references/worker-brief.md (each worker reads it; the coordinator reads it once)
STEP 4 (SYNTHESIS):  references/report-template.md + references/tech-daily.md
PDF ASKED FOR ONLY:  references/pdf-rules.md + the pdf skill
```

## Run cost tally

Keep a running token estimate from the moment this skill loads: tool calls (N), plus workers' counts; in = tool
results and file reads at characters ÷ 4 (prose) or ÷ 3 (tables, JSON); out = everything written. Report it as the
last line of the chat reply: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`.
Label it "est." and round to the nearest 1k (0.1k under 10k). If run inside another skill, print no separate line.

## Fixed references

Use these exactly; never reconstruct them from memory.

| What | Value |
|---|---|
| Universe | Companies DB, data source `collection://dafc595f-4910-83ae-854b-87195fe454aa` (page `f7fc595f4910827c8de881228837e628`; columns Company, Ticker, Sector, Tier): the name's Tier and Sector (Step 0 item 2), which set the tier rules in `references/skill-sweep.md` and the Tech Daily `extra` card. A deep dive runs on any company Bobby names, in the DB or not; peers come from the research (W7). |
| Output | Bobby Tech Daily artifact `https://claude.ai/code/artifact/1c5dbf57-f845-4522-a1af-9ad046ecd7b9` (page https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc), collection `stock_deep` (doc id = the Stocks key; `init*` tabs), per `references/tech-daily.md`. Also read: `meta_thesis`, `questions`, `tw_claims`, `qr_model`, `insider_selling`, files `li/bt.json`, `li/data.json`. PDF only when asked. |
| Anthropic Output | Page ID `2d0c595f4910838a82bf0110e2694937`: where the skill sweep finds other skills' pages and where Phase B skills publish. This skill publishes no Anthropic Output page of its own. |
| Feedback page | OpenClaw Agent Feedback, page ID `576c595f491082d689e581151461103e`: toggles "Global Feedback to be read by every agent", "Idea Generator Agent" (framework rules), "Thesis Builder Feedback" (tenet rules) and any Initiation or Deep dive toggle (none on the page as of 2026-12-12) |
| Datapoint Filter | the `datapoint-filter` skill (`datapoint-filter/SKILL.md` + `references/entry-contract.md`): admission test, stored-evidence check, compression standard, ten-field entry contract (set `loaded_by` to `initiation-optimized`) and auto-load gate for every datapoint. If it cannot be found, stop and tell Bobby; never filter from memory. |
| Supabase | `mcp__Supabase__execute_sql`, project and table per the filter's Auto-load policy (`hftouzahniiwigcchvje`, `public.research_evidence`); `research_id` via `research_directory`; scores in `evidence_scores`, stored competitors in `research` |
| Notion context | Datapoint Summarizer Research Context `32ec595f491081c6a75cd434e669795d`; Company_Datapoints `collection://db78c410-9053-4faa-961b-f9ff5815390e`; thesis, Revised and call-notes pages (Step 1); Data Tracker `32aa883333de8045a48bf6931a309ca9` (`references/thesis-conviction.md` §1) |
| Scripts | `scripts/to_stock_deep.py` (Tech Daily document); `references/report_template.py` (the report store; PDF build) |
| Scratch | the run folder `<run>/`: `notes/`, `numbers/`, `sweep.md`, `sweep/`, `alphasense/`, `web/` |

## Tools (load in one ToolSearch call, then call by exact name)

`select:mcp__SRS_MCP__alphasense_doc_search,mcp__SRS_MCP__alphasense_genai,mcp__SRS_MCP__alphasense_check,mcp__SRS_MCP__srs_documents,mcp__SRS_MCP__va_company_data,mcp__SRS_MCP__snowflake,mcp__SRS_MCP__skills_manager,mcp__SRS_MCP__skills_manager_edit,mcp__FactSet__FactSet_EstimatesConsensus,mcp__FactSet__FactSet_Fundamentals,mcp__FactSet__FactSet_GlobalPrices,mcp__FactSet__FactSet_People,mcp__FactSet__FactSet_Ownership,mcp__FactSet__FactSet_CalendarEvents,mcp__Microsoft_365__outlook_email_search,mcp__Microsoft_365__read_resource,mcp__Microsoft_365__sharepoint_search,mcp__Microsoft_365__chat_message_search,mcp__Notion__notion-fetch,mcp__Notion__notion-search,mcp__Supabase__execute_sql,mcp__Slack__slack_search_public_and_private,mcp__claude-artifacts__read_file,mcp__claude-artifacts__list_artifacts,mcp__Canary_Data__key_debates_list,mcp__Canary_Data__key_debates_detail,mcp__Canary_Data__flag_screen,mcp__Canary_Data__insider_trading,mcp__Insider_Score__get_insider_transactions,mcp__Insider_Score__tenb5_plans,mcp__Insider_Score__company_fund_holders,ArtifactData`

Do not explore for other tools. Canary and InsiderScore are optional: if they do not load, log it in the Reading
Tracker. The browser is checked separately (Step 0 item 3). Workers load only their stream's subset
(`references/sources.md` → "Load in one go").

## Precedence

Bobby in this conversation > this file's **Named overrides** (dated, below) > the Datapoint Filter (its Notion
master text, then the installed copy).

Feedback toggles (Global, Idea Generator Agent, Thesis Builder Feedback, any Initiation or Deep dive toggle) govern retrieval, layout and
formatting; a rule there dated after this SKILL.md's version overrides this file on those points. They do not change
admission, the entry contract or the auto-load gate. If a toggle would, follow the filter and report the conflict in
Inputs until Bobby makes it a named override here.

**Named overrides:**
- **Auto-load (standing rule of this skill, recorded 2026-12-12):** kept datapoint rows load to Supabase per the
  filter's Auto-load policy steps B–D (Step 5 item 2), although the filter's Auto-load Scope does not list this skill.

---

## Step 0 — Preflight

1. **Standing rules.** `notion-fetch` the feedback page (OpenClaw Agent Feedback, `576c595f491082d689e581151461103e`;
   ~400k characters and saved to a file, so extract toggles by title with a script, never read it whole) and apply
   "Global Feedback to be read by every agent" (all sub-toggles: Investment Philosophy, Investment Criteria, What is a
   good long / short, Formatting, Readability, Key Files to note, Sourcing), "Idea Generator Agent" (framework rules
   dated after `references/user-framework.md`'s copy date), "Thesis Builder Feedback" (its tenet and Thesis rules
   govern the Thesis & conviction tab) and any toggle titled Initiation or Deep dive; they
   override defaults per Precedence. If there is no such toggle, say so in Inputs and continue. Note each toggle's
   latest dated rule. This fetch also serves the filter's Step 0 (Step 1). If the page cannot be fetched, continue and
   say so in Inputs.
2. **Ticker.** Confirm ticker + exchange (CRDO-US, 5803-JP) and the company's aliases (old names, product brands)
   for searching. Resolve every `research_id` from Supabase `research_directory` (some names sit under two). Look up
   its Tier and Sector in the
   Companies DB (`notion-search` on the data source in Fixed references); a name not in the DB is fine, say so in the
   plan.
3. **Tool check.** Load the tools under Tools above in one ToolSearch call. Then check which browser is
   connected: Claude in Chrome (`mcp__claude-in-chrome__*`, read the `chrome-browser` skill first) or the built-in
   browser (`mcp__Claude_Browser__*`, read the `built-in-browser` skill first).
   - **No logged-in browser in this session** (for example a cloud session): use the headless fallback in
     `references/sources.md` → "Headless browser (no logged-in browser)". It reads public pages (SemiAnalysis,
     Citrini and Substack archives, free posts and the free part of paid posts, IR sites), but not paywalled text.
     Paywalled full text comes from the email copies (paid subscriptions deliver the full post). Check the fallback
     works in preflight (open the SemiAnalysis archive, confirm text comes back). Say in the plan which sources
     will be partial, recommend the Claude desktop app with Chrome for full coverage, and go ahead; log every
     paywalled piece that was neither in email nor public as "Paywalled, no logged-in browser".
4. **Framework refresh trigger.** If Bobby said "refresh my framework", follow `references/user-framework.md` →
   Refresh, and stop.
4b. **Update mode.** If Bobby said "update deep dive on X", "refresh the deep dive on X" or "what changed on X since
   the deep dive", or he asked for a deep dive on a name whose `init` tabs on Tech Daily are under 120 days old,
   follow `references/update-mode.md` instead of a full run (tell him which mode you chose and why; "full deep
   dive" forces a full run).
5. **Plan.** Tell Bobby in a few lines: ticker, window, peers you intend to cover, the workers you will launch, the
   skills the sweep will run, reuse and skip (from the Step 1 inventory, so build the plan after it), any missing
   tools, and the run cost order of magnitude (a full deep dive with the sweep is well over a million tokens plus one
   paid AlphaSense GenSearch per expert-call batch). Then start without waiting, unless a required tool is missing.

## Step 1 — Standards, context and skill inventory (coordinator, in parallel)

- Read `references/user-framework.md` (Bobby's long/short framework) and the `datapoint-filter` skill with its
  `references/entry-contract.md`; run the filter's Step 0 with the feedback copy fetched in Step 0 item 1 (do not
  fetch it twice). Record the filter's version and any Notion master vs installed drift for Inputs. If the
  filter skill cannot be found, stop and tell Bobby; never filter from memory.
- **Notion context**, all in one parallel block:
  - `notion-fetch` the Datapoint Summarizer Research Context `32ec595f491081c6a75cd434e669795d` (live theses, open
    questions, bear cases).
  - `notion-search` "[TICKER] thesis", "[TICKER] expert call", "[TICKER] investor day/conference"; fetch the thesis
    page (`[TICKER] Thesis`) and note its **Expert Calls** section: calls already
    summarised there by the alphasense-expert-calls skill are reused, not paid for again. Open **every nested page
    and toggle, including each call note's tabs** (Tier 1 evidence). Also `notion-search` "[TICKER] Thesis - Revised"
    and read **every Revised page** (undated and dated `- Revised (YYYY-MM-DD)` versions), newest first. The Revised
    pages are **one source among all the others**, not the frame for the deep dive (`references/thesis-conviction.md`
    §1). Fetch the Data Tracker rows for the ticker.
  - `notion-search` "[TICKER]" in `collection://db78c410-9053-4faa-961b-f9ff5815390e` (Company_Datapoints).
  - Company call notes: `notion-search` "[TICKER]" and the company name across the team call-notes databases.
- **Stored evidence:** resolve every `research_id` the company sits under (with its stored competitors) and pull
  12 months of `research_evidence` with `evidence_scores` (SQL in `references/thesis-conviction.md` §1). The rows
  are input, and the window's rows are the duplicate check for Step 4 (filter Auto-load policy step A).
- **Existing Tech Daily tabs:** `ArtifactData get` collection `stock_deep`, doc id = the Stocks key, `out_dir` = the
  run folder.
- **What moves the stock:** read the Tech Daily files `li/bt.json` (stock signals backtest) and `li/data.json`
  (fundamental leading indicators) and the `meta_thesis` and `tw_claims` documents for the key, per
  `references/our-view.md` §3. Write `<run>/numbers/moves.md`.
- **Skill inventory:** follow `references/skill-sweep.md` §1: for every company skill, find its latest output for
  this ticker and mark it fresh (reuse), stale or missing (run), not relevant, or blocked. Write `<run>/sweep.md`.
  Read the universe-level outputs (consensus revisions, comps screen, short screen, 13F, corporate access, macro)
  into `<run>/numbers/screens.md`.

## Step 2 — Numbers (coordinator, one parallel block)

FactSet: consensus Rev/EPS/EBITDA 3 years forward, surprise history 8 quarters (with `meanBefore` for the forward
quarter), ratings and PT history, management (People, `data_type='jobs'`), **monthly prices for the window plus the
SOX or relevant benchmark** (for the debate timeline), weekly prices for 2 years (chart), 13F/ownership.
Visible Alpha via `va_company_data`: KPI actuals and consensus by segment. Canary (if connected): key debates
list and detail, accounting and fraud flags, business quality, insider trading. InsiderScore: insider transactions,
10b5-1 plans, fund holders. Write everything to `<run>/numbers/` as files; keep only the summary in context.

## Step 3 — Research (parallel workers)

Launch the workers below **in one message** (Agent tool, `general-purpose`, background). Each prompt is
self-contained: ticker, company, aliases, `research_id`, window start and end, peers, the run folder, the browser
that is connected, and "Read `<skill dir>/references/worker-brief.md` and `references/sources.md` and follow them for
stream <X>". Each worker writes `<run>/notes/<stream>.md` and returns a summary of at most 300 words.

| Worker | Stream | What it must read (window = 9 months unless stated) |
|---|---|---|
| W1 | Company documents | Latest 10-K (Items 1, 1A, 7), three 10-Qs (MD&A, risk factors), material 8-Ks, **eight earnings calls**, every conference transcript and the last investor day (24 months), earnings slides (`srs_documents`) |
| W2 | Broker research | **Every** AlphaSense broker note on the company in the window, broker PDFs in the OneDrive Daily Research folder that name it, the two best initiations (any age) and two industry primers |
| W3 | Expert calls | **Every** AlphaSense expert call on the company in the window, plus calls on customers, suppliers and peers that discuss it; plus BWG, Third Bridge and Cleveland notes via `srs_documents`. Split into W3a/W3b/... at 25 calls per worker |
| W4 | Tech Specialist deep dive | Every Tech Specialist folder email in the window that names the company, its peers or its supply chain, and the same in the Research folder and the analysts' folders (Poojan, Rebecca, Adish); read it the way the tech-email-digest-new skill does |
| W5 | Independent research | SemiAnalysis, every paid Substack (Funda AI, TMT Breakout, Irrational Analysis, Chipstrat, Vik's and any other in the inbox), Citrini, Stratechery: email copies first, then the browser for archives and full paywalled posts |
| W6 | Web, X and trade press | Browser and web search: X (key analysts and the company), trade press, IR site, regulatory filings, job posts and product pages where relevant |
| W7 | Competitors | 2-4 peers (from earnings Q&A, 10-K competition, VA comps, broker notes, Supabase `competition_1-3`): last 4 transcripts, last investor day if ≤18 months, 6 months of broker notes and expert calls each; plus third-party share trackers and primers for each key market |
| W8 | Our own work | Everything SRS has said or built on the name, **no window limit** (go back to the first mention): Bobby's sent mail and emails to Karthik, Slack and Teams threads, Notion thesis, call-notes and META pages, elevator pitches, the Tech Daily `stock_deep`, `meta_thesis`, `questions` and `tw_claims` documents, and the OneDrive model for the name. Per `references/our-view.md` §1-2 |
| W9 | Industry primer | The two to four best industry primers (broker primers any age, third-party trackers, SemiAnalysis or Substack explainers, trade bodies), how the industry makes money and how its cycles ran. Per `references/our-view.md` §4 |

Run W3 and W2 first in the message: they take longest; W8 next (its findings frame the rest). **In the next message, launch the Phase A skills** that
the inventory marked stale or missing (`references/skill-sweep.md` §2-3: one background agent per skill, at most six
at once, earnings-review and quarterly-review first). If a worker stops early, relaunch it once with only its
unfinished items. Never send one item to two workers.

**Context protection:** the coordinator never reads source documents itself during Step 3. Work from the notes
files and summaries.

## Step 4 — Synthesis (coordinator)

1. **Merge notes.** Read every `notes/*.md` and `sweep/*.md`. Build the Reading Tracker from the workers' source
   logs and the sweep (one `Skill sweep` row per skill). Use the skill outputs as `references/skill-sweep.md` §4 says.
2. **Datapoints.** Run every candidate through the Datapoint Filter: admission test, compression standard,
   consolidation (relays are not corroboration; several independent experts with consistent numbers are), the
   stored-evidence check against Step 1's rows, and the ten-field entry contract (`loaded_by` = `initiation-optimized`). Keep the kept rows newest first
   in `DATAPOINTS`.
2b. **Our view and our numbers.** From W8 and `numbers/`: the `OUR_VIEW_*` and `VS_STREET_*` fields
   (`references/our-view.md` §1-2). State plainly where our earlier calls were right or wrong.
2c. **Primer and what moves the stock.** From W9, the industry-cycle sweep output and `numbers/moves.md`: the
   `PRIMER_*` and `MOVES_*` fields (`references/our-view.md` §3-4).
3. **The debate, last 9 months.** Month by month (or by debate phase if fewer phases): the stock's move absolute
   and vs the benchmark (Step 2 prices), what the debate was (from broker notes, expert calls, Tech Specialist and
   Substack debate logs, Canary key debates), which datapoints moved it, and where it landed. Then the debate today,
   what shifted, and what that says about the variables that matter now. Every row names its sources and dates.
   The key variables, bull/bear and key questions must follow from this timeline.
3b. **Tenets and competitor pull.** Write 3-6 falsifiable, quantified tenets that follow from the debate and the key
   variables (Bobby's own if he gave them; no stop to ask), then run the tenet-aware Supabase competitor pull and
   map every kept datapoint to a tenet (`Tenet` column), per `references/thesis-conviction.md` §2-4.
3c. **Conviction.** Rate each tenet and the overall thesis 1-10 under the confidence stack, with the conditional
   band, and fill the `THESIS_*` fields (`references/thesis-conviction.md` §5-6). The overall conviction, `RATING`
   and the key variables must agree.
4. **Fill the report.** Copy `references/report_template.py` to the run folder as `<ticker>_report.py` and fill
   every `# INJECT` block (spec in `references/report-template.md`). It is the single store of the report's
   content: the Tech Daily tabs and the optional PDF are both built from it. Do not rewrite helpers, styles or
   `build()`. Any field you cannot fill is set empty (`""` or `[]`) and the gap goes in the Reading Tracker; the
   scripts refuse to run while template placeholder text remains.
5. **Pre-publish checks:** bull/bear reflects genuine tension · every figure sourced and dated (none invented) ·
   2-4 key variables foregrounded · the debate timeline covers the full window · every expert call read appears in
   `EXPERT_CALLS` · gaps flagged · key questions specific and trackable · products in plain English · market share
   sourced and dated per key market · the primer reads to someone new to the industry · our view history covers every
   call we made, with how it played out · our numbers vs consensus filled, or the gap named ("no SRS model") ·
   the What Is Changing bullets read as Key Themes (quantified change → who benefits → who loses) · 3-6 tenets, each
   falsifiable and quantified, with a conviction score, contradicting evidence kept, an Investment read, and no
   tenet resting only on Tier 3 sources · the summary pitch carries its math against consensus.

## Reading Tracker — hard gate before publishing

Attempt every item and log the result. Access failures are written down ("No Citrini coverage of the company",
"Browser not connected: SemiAnalysis archive not read", "German issuer: Annual Report used"). Silence is not
acceptable. Non-US issuers: annual and half-year reports replace the 10-K and 10-Qs.

```
FILINGS         10-K (latest) · 10-Q ×3 (or equivalents) · material 8-Ks
TRANSCRIPTS     Earnings calls ×8 · conference transcripts (all in window) · last investor day (≤24 mo)
SELL-SIDE       All broker notes in window (AlphaSense + OneDrive Daily Research) · initiations ×2 · primers ×2
EXPERT CALLS    ALL AlphaSense expert calls in window (count found = count read, or each gap named) · BWG ·
                Third Bridge · Cleveland
TECH SPECIALIST All Tech Specialist, Research and analyst-folder emails in window naming the company, peers or
                supply chain
INDEPENDENT     SemiAnalysis · each paid Substack that covered the company · Citrini · Stratechery (in window)
WEB             X · trade press · IR site · regulatory filings
OUR WORK        Sent mail and emails to Karthik · Slack · Teams · Notion thesis, call notes and META pages · elevator
                pitches · Tech Daily stock_deep / meta_thesis / questions / tw_claims · OneDrive model
PRIMER          2-4 industry primers · industry-cycle output · stock signals backtest + leading indicators
COMPETITORS     Each of 2-4 peers: transcripts ×4 + investor day + 6 mo research + expert calls
SHARE DATA      Third-party tracker or primer per key market + one cross-check (or RC derived, labelled)
SKILL SWEEP     Every skill in references/skill-sweep.md: ran / reused (date) / not relevant / blocked, with links
DATABASES       VA KPIs · FactSet estimates/surprises/ratings/PTs/prices · Canary · InsiderScore ·
                Notion Company_Datapoints + Research Context + thesis page (every call-note tab) + every Revised
                page (titles, dates) + Data Tracker · Supabase research_evidence (subject 12 mo, every research_id) + competitor
                pull (rows per competitor) · likely mis-filed SB rows
INPUTS          Feedback toggles read (latest dated rule, any applied over this file) · Datapoint Filter version and
                drift · Companies DB tier · rule conflicts · anything that failed
```

**If the run is about to run out of context:** publish what is done (fields not filled set empty, gaps in the
tracker), tell Bobby what is read and not, and offer to continue; the next run re-reads the notes files in the run
folder and finishes the same document.

## Step 5 — Publish

1. **Tech Daily:** follow `references/tech-daily.md` (build with `scripts/to_stock_deep.py`, merge with the existing
   document, write with `ArtifactData`). Give Bobby the routes `#stocks/<KEY>/dd-init` and `#stocks/<KEY>/dd-init-thesis`.
2. **Supabase:** load the kept datapoint rows per the filter's Auto-load policy (steps B-D) and read them back, with
   `mcp__Supabase__execute_sql`: confirm the destination, gate each row, one multi-row insert, read back. Rows already
   stored fail the increment test in the Step 1 stored-evidence check, so reruns do not duplicate. Then end each
   `DATAPOINTS` Datapoint cell with `SB #id` or `Held: reason` and rewrite the tabs per `references/tech-daily.md`
   (`--prev`, `if_version`).
   Skip only if Bobby says "stage only", "dry run", "test" or "don't upload" (cells then read `Staged (would load)` or
   `Staged (Held: reason)`).
3. **PDF, only if asked:** read `references/pdf-rules.md` and the pdf skill, run `python <ticker>_report.py` in the
   run folder, look at a rendered page, send it with `SendUserFile` (display attach), and rerun step 1 with
   `--pdf <path>` so the Initiation tab mentions it.

4. **Phase B skills:** launch management-prep (with the key variables), meeting-prep, elevator-pitch, thesis-builder
   **with the tenets and competitor set pre-supplied** so it runs without stopping (`references/thesis-conviction.md`
   §7; or notion-cleaner when no thesis page exists), thesis-watch (seed or update the name's claims from the key
   variables, key questions and tenets) and, for portfolio names, meta-thesis-owner, per `references/skill-sweep.md` §2. Each publishes where it normally does.
   Thesis-page filing goes through these skills and follows the notion-cleaner template (material older than about
   18 months goes to Old). This skill itself publishes no Anthropic Output page and does not write to thesis pages;
   its loaded rows also reach the thesis page through the scheduled Thesis tracker task.

Report back per ticker: 🎯 Callouts first (Most positive / Most negative / Inflections, per
`references/report-template.md`), then implied rating and price, the three-line thesis, **the tenets with their
conviction scores and the overall score with its band** (flag any high-conviction, thin-support tenet, and invite
Bobby to edit the tenets), the debate today in two lines, key
variables, where our numbers differ from consensus and why, what our earlier calls on the name got right and wrong, counts read (broker notes, expert calls, Tech Specialist emails, independent pieces), datapoints kept and
loaded, the Tech Daily route, skills run / reused / skipped with links, and the source gaps. Then 📥 Inputs: feedback
toggles read, filter version, rule conflicts, anything that failed, the 📤 Supabase load block (loaded count and ID
range, held with reasons, duplicates skipped with the stored ID, failures) and the line
`Supabase: N loaded (IDs a–b) · H held · D duplicates skipped · F failed`. End with the cost tally line.

For several tickers, run Steps 1-4 per ticker with its own workers (at most two tickers' workers at once), and
write all the Tech Daily documents in one `ArtifactData batch`.

**Opt-outs:** "no sweep" skips the skill sweep; "no primer" skips W9 and the primer; "no thesis" skips the tenets,
conviction and Thesis & conviction tab; "skip <skill>" skips one skill; "sources only" runs only the
research workers.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
