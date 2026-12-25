# Our view, our numbers, what moves the stock, and the primer

Four parts of a deep dive that a broker initiation does not have. Workers W8 (our own work) and W9 (primer) and the
coordinator (Step 1 "What moves the stock", Step 4 items 2b-2c) follow this file.

## 1. Our own work on the name (W8)

No window limit: go back to the first mention. Search the ticker, the company name and its aliases in each place.

| Where | Tool | What to pull |
|---|---|---|
| Bobby's sent mail and emails to Karthik | Microsoft 365 `outlook_email_search` (sent items; from Bobby to Karthik; and any mail Bobby sent naming the company) | Every recommendation, sizing or rating call, with date and the price that day |
| Teams | Microsoft 365 `chat_message_search` | Threads where the team discussed the name |
| Slack | `slack_search_public_and_private` | Threads naming the company; who said what |
| Notion | `notion-search` thesis pages, call notes, META Agents pages, elevator pitches, earnings reviews | Thesis versions over time, pitches, tenets |
| Tech Daily | `ArtifactData get` collections `stock_deep`, `meta_thesis`, `questions`, `tw_claims` (doc id = key) | Past initiations, thesis-owner state, open questions, watched claims |
| OneDrive model | Microsoft 365 `sharepoint_search` "<ticker> model" / the company name in the Models folders; the Tech Daily QV tab (`qv/tools/models.json`) | File name, last saved date, the model's forecasts |
| Supabase | `research_evidence` rows the team loaded | Counted, not re-read |

Write the **Our calls** table (Date | What we said or did | Where | Price then) from these. Then the coordinator adds
the move since each call (FactSet prices, absolute and vs SOX) and a plain verdict: right, wrong or too early, and
why. A call is any recommendation, rating, sizing change, pitch, or a firm view written to Karthik. Do not judge
calls by hindsight alone: say what was knowable then.

Internal material is our opinion, not evidence: it never enters `DATAPOINTS` unless it quotes an outside primary
source, which is then cited directly.

## 2. Our numbers vs consensus (coordinator, Step 4 item 2b)

1. **Our model.** Use the latest OneDrive model for the name (W8 finds it). Read the forecast lines for the next two
   fiscal years: revenue, gross margin, EPS, and the segment or KPI lines that carry the thesis. Record the file and
   its last saved date in `VS_STREET_SOURCE`. If the model is older than the latest earnings print, say so.
2. **Consensus.** FactSet (Step 2) for revenue, gross margin, EPS; Visible Alpha `va_company_data` for segment and KPI
   lines, same periods.
3. **Bridge.** For each line, gap % = SRS ÷ consensus − 1. Name the driver of each material gap (above 3% on revenue,
   5% on EPS): units, price, share, mix or margin, and the datapoint that would prove it (dataset, date).
4. **No model.** Write "No SRS model for this name" in `VS_STREET_SOURCE`, fill the SRS column with the deep dive's own
   view only where the research supports a number (label it RC est.), and leave the rest blank.

## 3. What moves the stock (coordinator, Step 1)

Read the Tech Daily files with the claude-artifacts `read_file` tool (slug `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`,
`paths: ["li/bt.json", "li/data.json"]`). They are large: extract only the company's document with python from the
saved files (`docs[<key>]`; match on key, Bloomberg ticker or its first word).

- From `li/bt.json`: `read`, `status`, `summary`, the signals with verdict `works` or `weak` (label, style, t,
  cur_txt, zone, read), `trend` (median length, move and after-move of past uptrends and downtrends, RSI and
  revision lead weeks) and the open run.
- From `li/data.json`: indicators with class `leading` (name, lead quarters, correlation, latest value, source) and the
  `caught` line.
- From `tw_claims` (if present): the claims and their status.

Write `<run>/numbers/moves.md`, then fill `MOVES_*`. If the name has no document in either file, say so in
`MOVES_SUMMARY` and the Reading Tracker. Both files are refreshed on a schedule; quote their as-of dates.

## 4. Industry primer (W9, coordinator Step 4 item 2c)

Goal: a reader new to the industry can follow the rest of the report after reading it.

- **Read** 2-4 of the best primers, any age: broker industry primers (AlphaSense, filter on "primer", "industry
  overview", "101"), third-party trackers' overviews (Yole, TrendForce, Gartner, LightCounting, Dell'Oro, Omdia),
  SemiAnalysis and Substack explainers, trade-body reports. Prefer the most recent for numbers, the clearest for
  structure.
- **Cycles** from the industry-cycle skill output when the sweep ran it; else from the primers and FactSet history.
- **Write** plain English: every term in the glossary, every number dated and sourced. Keep it to what this stock
  needs, not a textbook.
