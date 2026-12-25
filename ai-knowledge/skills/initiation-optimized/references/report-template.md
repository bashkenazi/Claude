# Initiation Report Template

Load at the start of Step 4. The section specs below apply to the Tech Daily tabs and the PDF alike.

---

## Fields

Every section below maps to fields in `report_template.py` (the `INJECT` blocks). Fields you cannot fill are set
empty (`""` or `[]`) and the gap goes in `READING_TRACKER`. PDF-only layout rules live in `pdf-rules.md`.

## Callouts, Key Themes and Inputs (shared conventions)

The report has no separate fields for these; they map onto existing places, so no template code changes:

- **🎯 Callouts** lead the chat report-back (SKILL.md Step 5) in three labelled groups, honest-fill ("None this
  run"): **Most positive** and **Most negative** (the 1-3 most model-moving rows of `DATAPOINTS` each) and
  **Inflections** (from `DEBATE_SHIFTS`, `MGMT_SENTIMENT_DATA` and, in update mode, `DELTA_SUMMARY`).
- **🔄 Key Themes** are the Section 1 **What Is Changing** bullets (`EXEC_CHANGES`), written to the Key Themes test
  below.
- **📥 Inputs** are the `INPUTS` rows of the Reading Tracker (Section 13), plus the Inputs block that ends the chat
  report-back (with the 📤 Supabase load block).

---

## Section Order (v5 — canonical)

0. Cover Page
1. Executive Summary
1b. Thesis and Conviction
2. Business Overview
2b. Industry Primer
3. Financial Analysis
3b. Our Numbers vs Consensus
4. Inflection Analysis
5. Competitive Landscape
6. End Market Analysis
7. Valuation
7b. What Moves the Stock
8. Bull Case vs. Bear Case
9. The Debate: Last 9 Months
10. Datapoints, Expert Calls and Independent Research
11. Key Questions to Monitor + Management
12. Risk Factors
13. Research Sources & Reading Tracker
14. Our View History (SRS's own work on the name)
Update mode adds: What Changed Since the Last Deep Dive (first tab)

---

## Section 0 — Cover Page

Navy header · thesis (2-3 paras) · annotated 2yr weekly chart · key financial summary table with valuation rows.

---

## Section 1 — Executive Summary

**Company Overview** (2-3 sentences): business model, value prop, market position, why initiate now.

**What Is Changing** (2-4 bullets; these are the report's 🔄 Key Themes): key structural/idiosyncratic change, company vs. industry vs. macro, why now. Each bullet reads **what is changing** (quantified) → **who benefits** → **who loses**, naming tickers; a bullet without a quantified change or a winner/loser is cut.

**Bull/Bear one-liner each** + what resolves the debate.

**3 Key Variables Table**
Columns: # | Variable | Why It Matters | Current Read | Track Via

---

## Section 1b — Thesis and Conviction

Fields `THESIS_PITCH`, `THESIS_OVERALL`, `THESIS_CONVICTION`, `THESIS_TENETS`, `THESIS_CHANGE_MIND`; spec and method
in `references/thesis-conviction.md` §4-6. The whole thesis should be readable in ten seconds from the summary pitch
plus the conviction table. Tenet titles are full-sentence stances (`Tenet N - ... - Conviction X/10` on the tab), so
the headers alone tell the thesis; each tenet holds about 10 newest-first bullets (supporting and contradicting),
sub-tenets where it has distinct parts, and ends with its Investment read.

---

## Section 2 — Business Overview

**Products Explained — REQUIRED, first thing in Section 2** (fields `PRODUCTS_PRIMER`, `PRODUCTS_DATA`):
Written for a smart reader who has never seen the industry. Plain English: no acronym without its meaning, no spec numbers without what they mean in practice.
- `PRODUCTS_PRIMER` (one paragraph): what problem the company solves, what its products physically are or do, and where they sit in the finished product or workflow. An everyday analogy is welcome where it is accurate.
- `PRODUCTS_DATA` (table, header row first): Product / family | What it is (one plain sentence) | What it does for the customer | Where it ends up (end products, use) | % of revenue | Competing products / substitutes.
  One row per product family that matters for revenue or the thesis (usually 3-6). % of revenue from filings, or "RC est." / "Not disclosed".

Example row (SiTime): "MEMS oscillator" | "A tiny chip that ticks at an exact rate, like a quartz watch crystal but made of silicon" | "Keeps every part of a system in step; steadier timing means faster, error-free data links" | "AI servers and switches, optical modules, phones, cars" | "~43% (CED)" | "Quartz crystals and oscillators (Epson, TXC, Murata)"

**Value Proposition** (para): core prop, why buy vs. alternatives, irreplaceability, switching costs, value chain position + leverage.

**Customer Profile + Key Suppliers** (para): archetypal customer, buying motivation, purchase/renewal cycle, top 3-5 customers if disclosed, key upstream suppliers + their pricing power.

**Supply Chain Position** (para): value chain map, upstream/midstream/downstream position, defensibility, pricing power + margin implications.

**Revenue Segments — TWO TABLES REQUIRED:**

Table 1 — Commentary: Segment | % of Revenue | % of EBIT (state "Not disclosed" if unknown) | Key Product | Near-Term Mgmt Commentary | Longer-Term Mgmt Commentary

Table 2 — TAM + Market Share: Segment | TAM (RC Est.) | TAM Growth (Mgmt/SS) | Est. Market Share | Market Share Trend (summary; the full share tables live in Section 5)

Note: revenue % = RC estimates where not officially reported — flag this.

**What Matters** (bullets): value prop ROI/cost saving + economic/technical/end-user buyer split · competitive moat type + whether strengthened/weakened · KPI sensitivity (volume vs price vs mix) · whether change is idiosyncratic or structural, in estimates or not.

**Cost Structure + Capital Intensity** (bullets): gross margin drivers + trend + ceiling · fixed vs variable opex · capex as % revenue + FCF conversion · long-term margin targets vs current.

**Capital Allocation** (para): capex cycle, FCF trajectory, dividend policy, M&A history.

---

## Section 2b — Industry Primer

Written for a smart reader who has never covered the industry; read after "Products Explained", it should let them
follow every other section. Fields (all optional; empty ones are left out):

- `PRIMER_OVERVIEW` (1-2 paragraphs): what the industry makes, who pays for it and why, how big it is, and the one or
  two things that decide who wins.
- `PRIMER_VALUE_CHAIN` (table, header row first): Stage | Who (leaders) | What they sell | Pricing power and margins |
  Where the company sits. Upstream to end customer, 4-7 rows.
- `PRIMER_ECONOMICS` (bullets): how revenue is built (units × price, content per system, attach rates), cost
  structure, capacity and lead times, what sets pricing, typical margins through a cycle.
- `PRIMER_CYCLE` (bullets): how past cycles ran (dates, peak-to-trough revenue and margin, what turned them), where we
  are now and the tell-tale signs of a turn. From the industry-cycle skill and W9.
- `PRIMER_DRIVERS` (table): Driver | How it reaches revenue or EPS | Sensitivity (e.g. +10% ASP ≈ +X% EPS) | Where to
  track it (dataset, frequency, next date). These are the inputs a model of the company needs.
- `PRIMER_GLOSSARY` (table): Term | Plain meaning | Why it matters for this stock. 8-15 terms the rest of the report uses.
- `PRIMER_READING` (table): Date | Primer (title, author or firm) | Why read it. The 2-4 best primers found by W9.

---

## Section 3 — Financial Analysis

**P&L Summary Table**
Columns: Metric | FY2020A | FY2021A | FY2022A | FY2023A | FY2024A | FY2025A | FY2026E | FY2027E
Estimated years: LYELLOW background. Always include separate Gross Margin and EBITDA Margin rows.

**Guidance Beat Table — THREE MANDATORY VIEWS:**
1. Reported revenue vs. company's own guidance range
2. Reported revenue vs. street consensus at announcement (FactSet QTR surprise data)
3. **Forward guidance surprise**: management's next-quarter guidance midpoint vs. what street was modelling for that forward quarter at the time of the call — derive from FactSet `meanBefore` / earliest surprise snapshot for forward period. **Most important column** for predicting estimate revision direction.

Columns: Quarter | Reported Rev | vs Own Guidance | vs Street | EPS vs Street | Fwd Qtr Guidance Given | Street Fwd Est at Time | Fwd Guidance vs Street

Flag most recent unactualised forward guidance row in LRED. `surpriseBefore` for the NEXT quarter = proxy for street consensus at reporting time.

---

## Section 3b — Our Numbers vs Consensus

Fields `VS_STREET_DATA`, `VS_STREET_NOTES`, `VS_STREET_SOURCE` (`references/our-view.md` §2).

- `VS_STREET_DATA` (table, header row first): Metric | Period | SRS | Consensus | Gap (%) | Driver of the gap | What
  would prove it (datapoint, date). Revenue, gross margin, EPS for the next two fiscal years, plus the 2-4 segment or
  KPI lines that carry the thesis.
- `VS_STREET_NOTES` (bullets): the two or three gaps that matter, in plain words, with what the stock would do if we
  are right.
- `VS_STREET_SOURCE` (one line): which model (file, last saved date) or "No SRS model for this name: gaps are the
  deep dive's own estimates, labelled RC est." Never leave the section silent.

---

## Section 4 — Inflection Analysis

Three sub-sections, bullets with sourcing (date, source, quote):

**End Market & Demand Inflections**: TAM expansions, new application vectors, AI/tech demand shifts, new customer categories, supply constraints → pricing power. Specific traceable datapoints: hyperscaler capex, supply tightness, channel checks.

**Management Sentiment Inflections** (table): Period | Key Statement/Tone | Significance. Track: cautious→optimistic shifts, first-time opportunity quantification, guidance style changes. Cover last 4-8 quarters.

**Supply Chain / Customer / Supplier Inflections**: customer capex commitments/capacity investments/RFPs, supplier capacity changes, competitive read-throughs from peers/distributors, expert call evidence (archetype, date, key statement).

---

## Section 5 — Competitive Landscape

**Industry Market Share — REQUIRED, first thing in Section 5** (fields `MARKET_SHARE_DATA`, `MARKET_SHARE_NOTES`):
One table per market the company competes in that matters to the thesis (usually 1-3). `MARKET_SHARE_DATA` is a list of dicts:
`{"market": "MEMS + quartz timing (revenue)", "size": "$11-12B CY25 (mgmt); $X (Yole)", "basis": "revenue", "source": "Yole Jun-26; TrendForce; RC derived", "rows": [[company, share now, share ~3 yrs ago, trend (gaining / stable / losing), why]]}`
- Top 4-6 players plus "Others" so shares sum to ~100%. Subject company in the first row.
- Every share is sourced and dated. Prefer third-party trackers (Gartner, IDC, Yole, TrendForce, Omdia, Counterpoint, Dell'Oro, LightCounting) and industry primers; cross-check with at least one other source and show both when they disagree.
- Where no tracker exists, derive share bottom-up (company or peer segment revenue ÷ market size) and label it "RC derived". Never leave a share unexplained.
- `MARKET_SHARE_NOTES` (bullets): who is gaining or losing and why, share-shift drivers (technology change, pricing, capacity, customer qualification), and what share the company or consensus assumes for the out-years.

**Peer Summaries** (2-3 prose paras, one per close peer): business model, size, strategic focus, what makes them a comp, key differences.

**Competitor Financial + Valuation Table:**
Columns: Company | Focus | Market Cap | FY[A] Rev | FY[E+1] Rev | FY[E+2] Rev | FY[E+1] EPS | FY[E+2] EPS | FY[E+1] P/E | FY[E+2] P/E | Notes
CRITICAL: subject company is FIRST ROW with distinct background. Pull from FactSet. Note currency conversions.

**Competitive Risk by Segment Table:**
Columns: Segment | Company Position | Competitor(s) | Risk Level

---

## Section 6 — End Market Analysis

One sub-section per segment covering: TAM (bottoms-up or top-down) + penetration + growth rate · 2-3 secular trends (cycle stage) · value chain + high-leverage bottlenecks · pricing power drivers · barriers to entry · industry-level risks (regulatory, disruption, commodity, geopolitical, cyclicality).

---

## Section 7 — Valuation

**Historical Multiples Table**: Current | 1yr avg | 3yr avg | 5yr avg for NTM P/E, EV/EBITDA, EV/Sales, P/FCF. Explain premium/discount vs. history and peers.

**Broker PT Methodologies Table:**
Columns: Broker | Rating | Price Target | Methodology | Key Assumptions | Last Updated

**Holder Base + Technical Setup** (bullets): major institutional holders + recent 13F changes · insider ownership % + insider selling patterns last 12mo · short interest (% float, days to cover, trend).

**Catalysts**: upcoming events/datapoints that could close view-vs-street gap (earnings, analyst days, product launches, regulatory decisions, contract wins). Path to market agreeing with bull case.

---

## Section 7b — What Moves the Stock

From `numbers/moves.md` (`references/our-view.md` §3). Fields `MOVES_SUMMARY`, `MOVES_SIGNALS`, `MOVES_LEADING`,
`MOVES_TRENDS`.

- `MOVES_SUMMARY` (bullets, 3-5): which readings have come before this stock's big moves, and what they read now.
- `MOVES_SIGNALS` (table): Signal | Verdict (works / weak) | How it works (momentum / contrarian) | t-stat | Reading
  now | Read now. Only signals that work or are weak, from `li/bt.json`.
- `MOVES_LEADING` (table): Indicator | Leads revenue growth by | Correlation | Latest reading | Source. From
  `li/data.json`; leading indicators only.
- `MOVES_TRENDS` (bullets): past uptrends and downtrends (median length, move, what marked the top and bottom) and
  where the current trend stands against them.

Link the Tech Daily routes `#stocks/<KEY>/leadind` in the first bullet.

---

## Section 8 — Bull Case vs. Bear Case

Structured bull list + bear list (not prose). Synthesis paragraph: key variable that resolves the debate.

---

## Section 9 — The Debate: Last 9 Months

Fields `DEBATE_NOW`, `DEBATE_TIMELINE`, `DEBATE_SHIFTS`, `TECH_SPECIALIST_NOTES`. This is what a deep dive adds over
a standard initiation: how the market's argument about the stock moved, and which facts moved it.

- `DEBATE_NOW` (3-5 sentences): the question the stock turns on today, each side's best evidence, and what the
  price and consensus already assume.
- `DEBATE_TIMELINE` (table, header row first, oldest first): Period | Stock move (absolute and vs the SOX or the
  relevant benchmark) | What the debate was | Datapoints that moved it (each with source and date) | Where it
  landed. One row per month, or per phase when the debate held for several months. Cover the whole window.
  Built from the workers' Debate logs, broker notes, expert calls, the Tech Specialist folder, Substacks,
  SemiAnalysis, Citrini, Canary key debates and FactSet monthly prices.
- `DEBATE_SHIFTS` (bullets): what changed over the window (a bear point resolved, a new worry, a variable that
  stopped mattering) and what that implies for the key variables now.
- `TECH_SPECIALIST_NOTES` (bullets, dated and attributed): sell-side tech specialist and desk reads from the Tech
  Specialist folder: positioning, crowding, pushback, the datapoints the desk was trading on.

The Key Variables (Section 1), the tenets (Section 1b), bull/bear (Section 8) and Key Questions (Section 11) must
follow from this section.

---

## Section 10 — Datapoints, Expert Calls and Independent Research

- `DATAPOINTS` (table, header row first, newest first): Date | Datapoint | Primary source | Where found | Source
  type | Tenet (`T1`-`T6` or `Other`) | Impact. Only rows that passed the Datapoint Filter, worded to its compression standard; the same rows are
  loaded to Supabase.
- `EXPERT_CALLS` (table): Date | Expert (role, current or former, company) | Key takeaways (numbers first) | Read for
  the thesis. One row for **every** AlphaSense expert call read in the window, including calls reused from the
  thesis page.
- `INDEPENDENT_RESEARCH` (table): Date | Source | Piece | View on the company | Key datapoints. SemiAnalysis, each
  paid Substack (Funda AI, TMT Breakout and others), Citrini, Stratechery and other independents.

---

## Section 11 — Key Questions to Monitor + Management

**Key Questions** (5-8 items): Format: "Question X: [what to watch] — [why it matters] — [how to check it]". Specific and trackable.

**Management Table** (place AFTER Key Questions):
Bullet points above table: major management changes last 12mo.
Columns: Name | Title | Tenure at Company | Start Date | Prior Role | Bonus/Compensation
- Tenure: FactSet People API (data_type='jobs')
- Compensation: proxy/remuneration report. Note: FactSet company_compensation = US only; for non-US read Annual Report remuneration section.

---

## Section 12 — Risk Factors

Table: Risk | Description | Severity (H/M/L) | Likelihood (H/M/L) | Mitigant
Top 5-8 risks, ranked. For each: probability, magnitude, trigger conditions.

---

## Section 13 — Research Sources & Reading Tracker

Complete tracker: every source attempted, read status, access gaps with reasons.

Add rows with Category `INPUTS` (Category | Source | Status): each feedback toggle read with its latest dated rule
and any rule applied over SKILL.md; the Datapoint Filter version and Notion master vs installed drift; the Companies DB
tier; rule conflicts (toggle vs filter, and which was followed); anything that failed.

---

## Section 14 — Our View History

From W8 (`references/our-view.md` §1). Fields `OUR_VIEW_NOW`, `OUR_VIEW_HISTORY`, `OUR_WORK`.

- `OUR_VIEW_NOW` (2-3 sentences): our stance today, how long we have held it, and what has changed in how we think
  about the name.
- `OUR_VIEW_HISTORY` (table, header row first, oldest first): Date | What we said or did (pitch, rating, email to
  Karthik, sizing call) | Where (link or title) | Price then | Move since (absolute and vs SOX) | Right or wrong, and
  why. Every call we made, not a sample.
- `OUR_WORK` (table): Date | Item (model, thesis page, call note, Slack or Teams thread, deck) | Owner | What it holds
  | Link. The index of everything SRS has on the name.

---

## Update mode — What Changed Since the Last Deep Dive

Fields `DELTA_SINCE`, `DELTA_SUMMARY`, `DELTA_DATA` (`references/update-mode.md`).
- `DELTA_SINCE` (date of the previous run) and `DELTA_SUMMARY` (3-5 bullets: what changed in the view, the numbers
  and the debate, with rating dots).
- `DELTA_DATA` (table): Section | Before | Now | Why it changed (source, date). One row per key variable, rating,
  tenet conviction, our-vs-street gap, bull or bear point and key question that moved.
