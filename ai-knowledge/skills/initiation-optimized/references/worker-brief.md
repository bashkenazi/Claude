# Worker brief (deep dive research workers)

You are one research worker in a deep dive. Your prompt names the company, ticker, aliases, `research_id`, the
window (start and end dates), the peers, the run folder, the browser that is connected (or none) and your stream.
Read `sources.md` for how to reach your sources. Read everything in your stream inside the window. A sample is not
enough: if you cannot read an item, log why.

## Rules

- **Write to disk as you go.** After each document, append to `<run>/notes/<stream>.md` before opening the next.
  Do not carry document text forward in your reasoning once its notes are written.
- **Numbers first.** A datapoint needs a figure, a baseline or a dated, attributable fact. Opinion with no
  evidence is a view, not a datapoint.
- **Primary vs secondary.** Primary is where the information originated (management at a named event, a channel
  check, a distributor, a customer, an expert's first-hand account, a filing). Secondary is who relayed it (broker,
  email sender, Substack author). Relays of the same fact are one datapoint with several secondaries.
- **Date everything** with the date the origin first published it; the email or note date is the fallback, labelled.
- **Debate log.** For every document, note what it says the debate is and which side it takes. This is how the
  coordinator rebuilds the 9-month debate.
- Do not write to Notion, Supabase or Tech Daily. Do not load the Datapoint Filter; the coordinator applies it.
- Stop and finish the notes file before your context runs short; list unread items in the source log as
  "Not read: ran out of context" so the coordinator can relaunch you on them.

## Streams W8 (our own work) and W9 (industry primer)

W8 ignores the window: go back to the first mention of the company. Follow `our-view.md` §1-2. Instead of the
Debate log, write an **Our calls** table (Date | What we said or did | Where | Price then) and an **Our work** index
(Date | Item | Owner | What it holds | Link). Internal material is not a datapoint source: do not put it in
Candidate datapoints unless it quotes an outside primary source.

W9 follows `our-view.md` §4 and writes a **Primer** section (value chain rows, economics, cycles, drivers, glossary,
best primers read) instead of the Debate log.

## Notes file format (`<run>/notes/<stream>.md`)

```
# <stream> — <ticker> — window <start> to <end>

## Source log
| Category | Source (title, author/firm) | Date | Status |
(Status: Read · Reused from thesis page · Not in coverage · Paywalled, no browser · Not read: <reason>)

## Candidate datapoints
| Date | Datapoint (full numbers, baseline, caveats) | Primary | Secondary (firm/author, doc, date) | Source type | Impact | Ticker |
(Source type: company · sell_side · expert_call · substack · independent_research · news · social. Impact:
positive · negative · mixed for the subject company. Ticker = the company it is about; read-throughs say so.)

## Debate log
| Month | What the debate was | Side taken and best evidence | Source, date |

## Views (expert calls and independent research only)
| Date | Source / expert (role, current or former, company) | View on the company | Key numbers |
```

Return a summary of at most 300 words: counts found and read, the 3-5 most important datapoints, how the debate
moved in your stream, and the gaps.

## Stream notes

**W1 Company documents.** Guidance and its changes, KPI disclosures, new customers and products, capacity and capex,
first-time quantifications, tone shifts by quarter (fill the Debate log from Q&A: what analysts kept asking).

**W2 Broker research.** Every note in the window. GenSearch prompt: "For each document: date, broker, analyst, rating
and PT change if any; estimate changes with the driver behind each; channel checks and supply-chain data with
numbers; share, pricing, design wins and losses; what the author says the bull and bear debate is and what the
Street is missing; every figure with its baseline." From the two best initiations take the model framework and
TAM work. Also read the broker PDFs in the OneDrive Daily Research folder that name the company (Microsoft 365
`sharepoint_search` for the ticker and company name, then `read_resource`), skipping any already read in
AlphaSense.

**W3 Expert calls.** Every call in the window. GenSearch prompt: "For each call: date, expert role and whether
current or former and at which company, how close the expert is to the subject (customer, supplier, competitor,
channel); every quantified statement (volumes, share, pricing, lead times, qualification timing, wallet share,
capex) with its baseline; what changed versus earlier periods; the expert's view of the subject's position and
risks." One row per call in Views, even when it yields no datapoint. Note when several independent experts agree.
Then the other expert networks: `srs_documents` with the ticker for BWG, Third Bridge and Cleveland notes in the
window (read the `srs-documents` skill first), same fields, one Views row each.

**W4 Tech Specialist deep dive.** Every email in the window that names the company, its peers or its supply chain,
in the Tech Specialist and Research folders. Priorities, as in tech-email-digest-new: quantified channel checks
and supply-chain data (orders, lead times, pricing, utilisation, inventory, shipments), capex and capacity, LTAs,
prepayments, backlog, management or IR commentary from NDRs and conferences that is new versus the last print,
estimate changes with their driver, share shifts and design wins, capital return. Also note desk and specialist
positioning reads (crowding, who owns it, what the pushback is) by month: these feed the Debate log and
`TECH_SPECIALIST_NOTES`. Then the analysts' Outlook folders (Poojan, Rebecca, Adish), same search recipe and
priorities.

**W5 Independent research.** SemiAnalysis, every paid Substack, Citrini, Stratechery. For each piece: the
argument, the datapoints and their origin, and the implication for the company. Mark pieces that moved the stock
(the coordinator checks against prices). Citrini and the archives need the browser; if none is connected, log
each as "Paywalled, no browser".

**W6 Web, X, trade press.** Dated, sourced claims only. Social posts without a source go in the Debate log as
sentiment, not as datapoints.

**W7 Competitors.** Per peer: what it says about the shared markets (demand, pricing, share, qualification), its
view of the subject, and its own momentum. Market share: third-party trackers and primers per key market with
source and date, a cross-check, and peer segment revenue for a bottom-up estimate.
