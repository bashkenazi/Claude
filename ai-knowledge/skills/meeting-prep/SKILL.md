---
name: meeting-prep
description: Management meeting and conference prep for Bobby Ashkenazi (SRS). Works out what matters most for the stock, then keeps one running question list per ticker on the Bobby Tech Daily Stocks tab, with key debates and numbers at the top, sections adapted to the company, Key questions first, a suggested conversation flow, and before every question what the company said, when and with the number. Copies the team's questions from Poojan's and Bobby's call notes, runs the analyst day (long-term targets, TAMs, margin framework, year-on-year deltas), builds the dated log of what management said per key variable and the tone table, and for a meeting or conference prints the package of each company's quarterly review then its questions. Use whenever Bobby says management prep, run management prep on a ticker, prep me for a meeting, I have a meeting with a company, what should I ask, questions for a ticker, build me questions, question list, meeting questions, conference prep, QR with questions, UBS package, run the analyst day, pull or extract the analyst day, what did a company say at its analyst day, compare analyst day to last year, or gives a ticker and variables and asks what management has said ahead of a meeting. Not for the quarterly review alone (quarterly-review) or the earnings print (earnings-review).
user-invocable: true
argument-hint: "[tickers or a meeting or conference] [key variables] [package] [analyst day]"
---

# Meeting Prep

> **Output presentation:** everything this skill shows Bobby goes through the `presentation` skill before it is sent. See "Output presentation (required)" at the end.

Prepare Bobby for a management, IR or conference meeting. The output is a question list he can use in the room: what matters for the stock, then questions that each carry the context (what the company said, who, when, the number) so he does not have to look anything up. One running list per ticker lives on the Bobby Tech Daily Stocks tab and carries from meeting to meeting. For a meeting or conference, the package is each company's Quarterly Review followed by its questions.

This skill replaces management-prep and analyst-day. The analyst day runs as a step here, or on its own when Bobby asks for it.

## Run cost tally

Keep an estimated token tally from skill load to delivery, labelled "est.": tool calls (N); In = size of every tool result and file read (characters ÷ 4 for prose, ÷ 3 for tables, JSON and number-dense output); Out = everything written. Round to the nearest 1k (0.1k under 10k). Report it as the last chat line and in any page footer: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`. Inside another skill, do not print a separate line.

## Fixed references

| What | Where |
|---|---|
| Question rules (read first, every run) | Notion OpenClaw Agent Feedback `576c595f491082d689e581151461103e`: Global Feedback toggle **"Questions: always show what the company has said, and when, before the question (Bobby, 2026-12-01)"** (the numbered general principles and the detail beneath them), and the **"Management Prep Feedback"** and **"Analyst Day Feedback"** toggles. The page holds the full rules and examples; this file summarises them. Rules there dated after this file win. The page is ~350k characters: save the fetch to a file and pull the toggles with Python |
| Bobby Tech Daily (ArtifactData url) | `https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc` |
| Question lists | collection `questions`, doc id = ticker (non-alphanumerics as `_`), schema `srs-questions/1` (below). Shown on Stocks › company › My questions and the Question list view |
| Quarterly reviews | collection `qr_model`, written by the quarterly-review skill |
| Meeting schedule | collection `ca_snapshot` (read only; the corporate-access skill writes it): doc `companies` rows {ticker, name, next (next meeting date), last, history[], ir_contact}, doc `conferences` rows {id, name, broker, start, end, city, status, granted[{t, date, time, fmt, people, who}], not_granted[], pending} |
| Poojan's call notes (read only) | Notion data source `collection://5b59458c-17fb-419b-a090-21f85265a2e1` (📞 Poojan Call Notes) |
| Bobby's call notes (read only) | Notion data source `collection://094c595f-4910-8365-8067-87cc8550c3a0` (BA Master Call Notes) |
| Transcripts, filings, slides | SRS MCP `srs_documents` / `srs_documents_analyze`, source `quartr` (srs-documents skill for citation rules) |
| Notion output parent | Anthropic Output `2d0c595f4910838a82bf0110e2694937` (variable log and analyst day pages) |
| Package script | `scripts/build_package.py` (needs the quarterly-review skill's `scripts/qr_pdf.py`) |
| Analyst day procedure | `references/analyst-day.md` |
| Variable log and tone table | `references/variable-log.md` |

The Notion call-notes databases and the Tech Daily `ca_snapshot` and `qr_model` collections are read only for this skill: copy from them, never edit them. The only database this skill writes is `questions`.

## The question list document (srs-questions/1)

One document per ticker in collection `questions`. Read it before writing; keep everything already there.

```
{schema: "srs-questions/1", ticker, name, aliases: [tickers and local codes],
 meeting: "UBS confirmed, time TBC" (the next meeting, free text), updated: "YYYY-MM-DDTHH:MMZ",
 debates: [{title, numbers, why}],          // key debates and drivers, with the numbers behind each
 sections: [{name, note?, subs?: [names]}], // section order for this company
 flow: "one line: the suggested order of the conversation",
 push: "the one or two things to press on",
 items: [{id, n, q, tag, said, event, added, status, answer, source, key, section, sub}]}
```

Item fields:
- `id` = `<TICKER>-<origin>-<n>` (origin: the event key such as `ubs26`, `pj` for Poojan's notes, `ba` for Bobby's, `er3Q26` for earnings-review); `n` = running number across the list, never reused.
- `q` = the question, one clear ask (follow-ups as short sub-asks in the same text).
- `said` = the context: quotes and figures with who, event and date, then "Implied:" with any SRS math labelled. A few lines, not a paragraph.
- `tag` = optional theme code for the event (e.g. T1, FIN, REPRICE, '28), `event` = the meeting or conference ("UBS Dec-26"), `added` = YYYY-MM-DD.
- `status` = open | asked | answered | dropped; `answer` = the answer once asked, or for dropped the reason ("Superseded by questions 14–16").
- `source` = where it came from: "UBS prep", "Poojan UBS prep page (Notion, 📞 Poojan Call Notes)", "Bobby call notes (BA Master Call Notes, UBS page)", "earnings-review 3Q26". The package prints (Poojan) / (Bobby) from this field.
- `key` = true for the stock-driving questions; `section` / `sub` = where it sits.

Write with ArtifactData: `update` pinned with `if_version` for an existing document (send the full `items` list and the changed top-level fields), `set` to create one. Never delete items: drop them with a reason.

## Question principles (Bobby's corrections, 2026-12-01)

1. **First work out what matters most for the stock.** Before drafting, name the 2–4 drivers and the live bull/bear debate with numbers: the Thesis - Revised page (What Matters, tenets), the QR's key lines and guidance (`qr_model`), the sell-side key debates, and what moved the stock on the last print (the earnings-review quarter toggle). These become `debates` at the top, and every Key question ties to one of them.
2. **Every question carries its context**: what the company said, who, the event and date, the number, and how the language changed over time (earlier quote → later quote). Format: **Said (who, event, date):** quotes and figures → **Implied:** SRS math, labelled → the question. Never just point to a disclosure; pull the language. If management has not addressed it, say so and give the closest related statement. Keep it tight: a few lines, not a paragraph.
3. **Ask about what changed** since we last heard from them, and ask for the number, not the adjective (size the pieces they gave growth rates for; read commitment schedules year by year).
4. **Follow up only on important forward-looking statements**: the ones tied to the key drivers (targets, financing plans, commitments, timelines). Quote it with the date, then ask how it is going.
5. **Global or macro questions only when an event calls for them**: when Bobby or the team has set global questions for that event (e.g. UBS Dec-26: frontier-lab economics, RASA/China, data-center permitting, AI financing cost), with market numbers so answers compare across companies. Otherwise none.
6. **Peer comps only when they support a question**: a peer comparison appears only as the context of a question being asked.
7. Test whether the plan can be delivered (supply, power and permitting, policy, financing and customers' ability to pay, pricing pushback, efficiency gains), look for inconsistencies (statements over time, guidance vs long-term targets, commitment schedules, peers), and fit the question to who is in the room and to what they would not commit to last time.
8. **Integrate the team's questions.** Read Poojan's call notes and Bobby's BA Master Call Notes for the company and the event (meeting pages, conference prep pages, recent calls) before drafting. Copy their best questions (verbatim ask, add the `said` context), never edit the Notion pages, do not duplicate a question already on the list, and tag the source so the package shows (Poojan) or (Bobby). Bobby's own additions show what he cares about; give them weight.
9. **How many.** Write 15 new questions for a single management meeting (the long-standing count), spread across the sections and drivers, never piled on one; questions copied from the team and open questions carried over from earlier meetings do not count toward the 15. For a conference with many companies, scale per company to the meeting's importance and say what you chose. Each question is askable out loud in about 10–20 seconds: a short setup that shows the work, then an ask that forces a number, a direction, a trade-off or a timeline. Mix "what changed?" questions (anchor on a prior figure and date, ask for the delta: "On the Q4 call you put 2027 low-NA EUV units at 'at least 80'; is 80 now a floor?") with oblique ones (a one-line mechanism setup that gets at the variable sideways: unit economics, mix, substitution, cadence, second-order effects). A smart analyst hearing it should think Bobby knows the name, and management cannot answer it in one word.

## Structure of every list

1. **Key debates and drivers** (`debates`), each with the numbers behind it: reported figures with dates, guidance, consensus or SRS model, and what is implied. Reference block, not questions.
2. **Sections**, in an order that gives the conversation a flow:
   - **High-level**: one or two topical softballs to open.
   - **Growth**: always there, with a subsection per growth driver (segments, products, customers, capacity, pricing).
   - **Model**: margins and related items (gross and operating margin, opex, interest, capex intensity, returns).
   - **Competition & other**: competitors, policy and China, anything else.
   - Adapt per company. CoreWeave: **Financing** as its own section near the top, then Growth with subsections Backlog and customers, Capacity and delivery, **GPU rental rates** and GPU renewals, then Model, then Competition & other. A "Global themes" section only when the event has set global questions.
3. Within each section, **Key questions first** (`key: true`), then the rest.
4. **Suggested flow** (`flow`): one line on the order of the conversation; **Push on** (`push`): the one or two things to press.

## Workflow

### 0. Rules and inputs
1. Fetch the feedback page once, save it, and extract the toggles in Fixed references.
2. Inputs: one or more tickers, or a meeting or conference ("my meetings this week", "UBS"). For a meeting or conference, read `ca_snapshot` (ArtifactData get `companies` and `conferences`, with `out_dir`): companies with a `next` date in the window, and the conference's `granted` meetings (ticker, date, time, people, who). List the meetings found and proceed; do not ask unless no meeting can be found.
3. Key variables are optional. If Bobby names variables (e.g. "EUV units and ASPs"), split bundled variables into their component metrics (units vs ASPs become separate variables) and run the variable log (step 5). If he says "management prep" with a ticker and no variables, propose 2–5 from the debates and proceed.

### 1. What matters
Build `debates` (2–4 drivers, with numbers) from the sources in principle 1. Read the existing `questions` document for the ticker: carry its open questions forward, keep asked and answered ones with their answers, and note what was not committed to last time.

### 2. The corpus
- Quartr via `srs_documents`: the last 8 earnings calls plus every transcript (earnings and conference) from the trailing 12 months, the latest filing (10-Q / 10-K, CFO commentary) and the latest investor deck. Analyze with `srs_documents_analyze` in batches of 3–4 documents, naming every driver or variable explicitly and asking for quotes, speaker, event date and type for each point. The document's `date` metadata is authoritative over dates in the answer prose. If fewer than 8 calls exist, use what is there and say so.
- The analyst day step (`references/analyst-day.md`): the most recent analyst or investor day's long-term targets, TAMs, margin framework and revenue-model inputs, and the year-on-year deltas vs prior analyst days, from the IR deck and transcript. Fold the targets into `said` context for the forward questions; a gap between the street and the long-term targets is a question.
- The team's call notes (principle 8) and the last earnings-review quarter toggle (its Key Questions are already on the list with source "earnings-review").
- Run quarterly-review for the ticker if its `qr_model` document is older than the last print, so the package and the numbers in `said` agree.

### 3. Write the questions
Apply the principles and the structure. Each item gets its `said` context, `section`, `sub`, `key`, `source`, `event`, `added` and status `open`. Mark superseded questions `dropped` with the reason rather than deleting them.

### 4. Save to Tech Daily
Write the document (update pinned with `if_version`, or set for a new ticker), with `updated` set to now. One ArtifactData batch for several tickers (≤50 writes). Re-read on a version conflict and redo the write.

### 5. Variable log and tone table (when key variables are named, or on "management prep")
Follow `references/variable-log.md`: a dated log per variable split into **Reported** and **Forward** bullets with inflection arrows, then the 5-level tone-over-time table, from the step 2 corpus and the analyst day. Publish it as a Notion sub-page under Anthropic Output titled `Management Prep — [TICKER] — [YYYY-MM-DD]` (log, tone table, and the questions as on the Tech Daily list), and include it in the PDF when one is printed.

### 6. The package (meeting or conference, "QR with questions", "UBS package")
1. Run the **quarterly-review** skill for every ticker in the package (it refreshes and saves each `qr_model` document; a ticker with no SRS model gets the Visible Alpha QR).
2. Export both collections: ArtifactData `list` with `out_dir` `<work>/pkg` for `qr_model` and for `questions` (page with `query.cursor` until no `next_cursor`), so the print includes Bobby's page edits.
3. Print, companies in alphabetical order, each as its QR then its questions:
   ```bash
   python3 scripts/build_package.py --data <work>/pkg --tickers <T1> <T2> ... \
     --out <work>/<Event>_Package_QR_and_Questions.pdf --title "<Event>" --footer "SRS · <Event> package · Internal" \
     [--qr-scripts <quarterly-review skill dir>/scripts]
   ```
   The script finds `qr_pdf.py` in a sibling `quarterly-review/scripts` folder or `$QR_SCRIPTS`; pass `--qr-scripts` when the skills are installed elsewhere (for example `skills_manager view` of quarterly-review saved locally). Dropped questions are left out; asked or answered ones print their answer.
4. Check `pdfinfo` and look at one rendered QR page and one question page, then send the PDF with a download card. Per Bobby's "where it lives" rule, the lists stay in Tech Daily; the PDF is a print of them.

### 7. Analyst day on its own ("run the analyst day", "compare analyst day to last year")
Run `references/analyst-day.md` alone: extraction, optional year-on-year comparison (up to 3 prior years), Notion page `Analyst Day — [TICKER] — [Date]` under Anthropic Output, URL in chat. If a question list exists for the ticker, add any target worth asking about as new questions (source "analyst day YYYY-MM-DD").

### 8. After the meeting (close the loop)
When Bobby reports answers or shares notes, mark items `asked` or `answered` with the `answer` (who said it, date), add new follow-up questions, and update `meeting`. Answers that are datapoints go through the datapoint-filter skill as usual.

### Records the Tech Daily Management view reads
The Management view on the Bobby Tech Daily page lists the management-commentary log (step 5) and the analyst day output (step 7) as records with these fields: `skill`, `type`, `ticker`, `company`, `date`, `title`, `url`, `key_points`, `questions`, `sources`. Keep exactly these fields and the Notion title formats `Management Prep — [TICKER] — [YYYY-MM-DD]` and `Analyst Day — [TICKER] — [Date]`, so the view keeps working. Do not change the page itself.
- New records may be tagged `"skill": "meeting-prep"`, with `type` still "Management prep" or "Analyst day".
- The old tags `"skill": "management-prep"` and `"skill": "analyst-day"` remain valid history: leave existing records as they are and never retag them.

## Report back in chat
- What matters: the debates in one line each.
- Per ticker: questions written / copied from Poojan / copied from Bobby / carried over / dropped, and the Tech Daily link (Stocks › ticker › My questions).
- Key questions for the top ticker (or the single ticker), with their one-line context.
- Links: Notion page (variable log or analyst day) and the package PDF when printed.
- Gaps: transcripts missing, no analyst day, no QR, call notes not found.
- The token line.

## Edge cases
- **No analyst day:** say so and continue; the transcript corpus carries the context.
- **Sparse history on a driver:** a metric management rarely discusses (often ASPs) is a finding; say so and lean the questions toward forcing disclosure.
- **Ticker not on the Stocks tab:** writing its `questions` document adds it to the page.
- **Team notes conflict with the transcript:** keep the team's question, put the transcript figure in `said`, and note the difference.
- **Test or dry run:** draft the lists in chat and the scratchpad only; no Tech Daily or Notion writes.

## Output presentation (required)

Before anything from this skill reaches Bobby (chat reply, Notion page, email draft, HTML page, table or chart), load the `presentation` skill and apply its output contract and its final check. Keep this skill's own page layout, section order, destinations and stored-data rules (Supabase rows, entry contracts, field values); presentation governs how the output reads inside that layout: takeaway line first with the rating word and dots, the five-step rating (🟢🟢 / 🟢 / no dot / 🔴 / 🔴🔴) on every section header and every bullet or table row, ⚡ inflections leading the callouts, level plus change plus accel/decel on key metrics, a bolded skim path with YYYY-MM-DD dates, a succinct visible layer with detail behind toggles or expandable rows, and interactive tables and charts (sticky headers, frozen first column, fixed horizontal filter bar, multi-select filters, sort, search) built from the presentation template. Where this skill and presentation disagree on display, this skill's explicit layout wins and presentation fills in everything it does not specify.
