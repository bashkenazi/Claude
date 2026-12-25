---
name: presentation
description: Bobby Ashkenazi's (SRS) house style for how every output is read, laid out and visualized - the takeaway first, a five-step sentiment rating with green and red dots on every section and bullet, inflection points and rate of change called out, every point sourced with a click-through link to the original document, bolded skim path, succinct summary with click-to-expand detail, interactive tables and charts with sticky headers, a fixed horizontal filter bar, multi-select filters and sorting, and for models and estimate tables a colour key for where each number comes from, SRS vs Street on every row, Street revision arrows, click-to-trace formulas and source reliability flags. Use this for any answer, summary, digest, report, Notion page, email draft, dashboard, model, table or chart made for Bobby, even when he does not ask for formatting, and whenever he says make it readable, present this, format this, summarize, show me, chart, table, model or dashboard.
user-invocable: true
argument-hint: "[content or output to format]"
---

# Presentation standard

This is the layer every output for Bobby passes through before he sees it: chat answers, digests, Notion pages, emails, HTML pages, models, tables and charts. Other skills own *what* goes in (data, sources, filters); this skill owns *how it reads*. Where a skill sets its own page layout (earnings-review, tech-daily-standard, a digest's page format), keep that layout and apply this standard inside it.

Why it exists: Bobby reads fast and decides fast. He wants the conclusion in one line, the direction of every point visible at a glance, the change (not just the level) made obvious, and detail only when he chooses to open it.

## 1. The output contract (every output, every medium)

Build every output in this order. Nothing comes before the takeaway.

```
🟢🟢 **Takeaway: Very Positive.** One sentence: what happened and why it matters for the stock/view.

**Key callouts** (3-5, ranked by importance)
- 🟢🟢 **⚡ Inflection:** **the thesis-critical phrase** - **number**, **▲ change** vs prior (**accel/decel**) | [Source, **YYYY-MM-DD**](link to original)
- 🔴 **...**

## Section name - 🟢 Positive
One-line section verdict.
- 🟢 **bolded point** - supporting number ... | [Source, **YYYY-MM-DD**](link to original)
- (detail collapsed: toggle / details / expandable row)

## Section name - 🔴 Negative
...

**Inputs read:** every source the output used, with dates, each a link to the original.
```

Required in every output:
- **Takeaway line first** - rating label + dots + one sentence with the so-what. If the content is mixed, say what tips it.
- **Every section header carries a rating** from the five-step scale (section 2).
- **Every bullet / data point / table row starts with its dot.**
- **Succinct top, detail underneath.** The visible layer is takeaway, callouts, section verdicts and short bullets. Long evidence, tables, quotes and methodology go in a collapsed layer (section 6).
- **Every point is sourced and traceable** (section 5): who said it, where it reached us, the date, and a link that opens the original.
- **Inputs read** at the end: every source used, dated and linked.

## 2. Five-step sentiment scale

| Rating | Dots (text) | Colour (HTML) | Use when |
|---|---|---|---|
| Very Positive | 🟢🟢 | dark green #15803d | Broad or structural positive; big beat (≥5% rev/EPS, ≥100bp margin); step-change; a positive inflection |
| Positive | 🟢 | green #22c55e | Better than the bar / helps the thesis |
| Neutral | no dot | grey #9ca3af | Mixed, in line, or no read on the thesis |
| Negative | 🔴 | red #ef4444 | Worse than the bar / hurts the thesis |
| Very Negative | 🔴🔴 | dark red #b91c1c | Broad or structural negative; big miss (≥5% / ≥100bp); guide cut; a negative inflection |

- Rate the **direction of effect on the business** (growth, margins, competitive position, shareholder returns), not on a long or short view.
- Write the label in words on section headers and the takeaway (e.g. **"- 🔴 Negative"**); bullets carry dots only.
- A strong headline does not hide a miss: if any line is 🔴, it gets its own red bullet even when the overall rating is 🟢🟢.
- In HTML, neutral shows a hollow grey ring so dots stay column-aligned; in text it is no dot.

## 3. Inflection points and rate of change

The change matters more than the level, and a change in the change matters most.

- **Show level, change and direction of change** for every key metric: **Rev +32% y/y ▲ from +18% (+14pp accel)**; **GM 41.2% ▼ 120bp q/q (2nd straight decline)**.
- Arrows: **▲** improving, **▼** deteriorating, **▶** flat. Say **accel / decel** explicitly when growth rates are compared.
- **Flag an inflection** with **⚡ Inflection** in bold at the front of the bullet when: growth turns from decel to accel (or back), a margin trend reverses, a segment becomes large enough to move the company, a guide is raised/cut after the opposite, share starts moving, or pricing turns. Rate an inflection 🟢🟢 or 🔴🔴 when the evidence is strong: company-reported numbers or primary data, high confidence, or 2+ independent sources. A single medium- or low-confidence read (one broker's checks, one survey) keeps one dot, still carries ⚡, and says so: **(single source, medium confidence)**. A driver too small to move the whole company also keeps one dot (say why).
- Lead the Key callouts with inflections before steady-state points.
- In tables and charts: add a Δ column (change) and, where the data allows, a ΔΔ / accel column; mark inflection rows or points with ⚡ and a highlighted background (amber #fef3c7) or an annotated marker on the chart.
- **Consensus moves count as change too**: where Street estimates are shown, show which way they have been revised (section 8.3), not just the level.

## 4. Skim path: bolding, dates, wording, number format

- **Bold**: section headers, dates, all model-moving figures (numbers, %, multiples, capacity, ASPs, lead times, $, bp), confidence/impact labels, demand/supply descriptors, and **the thesis-critical phrase** - bold "**almost sold out for 2027**", not only "2027". Reading only bold text should give the story.
- Dates **YYYY-MM-DD** everywhere.
- Data point format: `🟢 **YYYY-MM-DD** | [Source](link to original) | **summary with bolded numbers**`.
- Lists of datapoints: **descending recency** (newest first) unless ranked by importance (callouts).
- Bullets short: one idea, ideally one line. A bullet that runs over two lines becomes a bolded lead phrase plus sub-bullets, or moves detail into the collapsed layer.
- Numbers first, cut framing words ("it is worth noting", "importantly").
- Every number has a unit and a comparison (vs consensus, vs bogey, vs prior, y/y).
- **Number format in tables and models:**
  - At most **one decimal** (none at 100 and above); percentages to one decimal (**32.4%**).
  - **"–"** for missing, blank for an exact zero, **"<0.1"** for a non-zero value that would round to zero.
  - Units in their own column or the header (**$bn**, **GW**, **%**), not repeated in every cell.
  - Period headers marked actual or estimate: **2025A**, **2026E**, **3Q26A**, **4Q26E**.
  - Every page or table shows **"Data as of YYYY-MM-DD"** in its header.

### Cards: what a source said (Bobby, 2026-12-25)
When the output shows what a source said (a call note, expert call, digest item, sell-side note, theme, META callout, pitch or watch item), use the **Output card** defined in the datapoint-filter skill (`references/output-card.md`; reference cards on the Notion master-text toggle): a bold one-line takeaway with dot, ticker or topic and the key number; 2-4 bullets each led by the **variable** (up to 5 on an idea or watch card); then the source line (who · seat · view · network · analyst · YYYY-MM-DD). Single datapoints in a list, tables, models and system pages are not cards.

## 5. Sourcing and trace-back to the original

Bobby must be able to check any number against where it came from in one click. Every callout, bullet, table row and chart point carries its source; every source opens the original document.

**What a source line holds:** primary source (who said it or produced the data: company, broker analyst, data vendor) | secondary source (how it reached us: email sender, platform) | date | link. Short form in bullets: `| [UBS, 2026-12-11](link)`; the full chain goes in the drill-down layer.

**Where the link comes from** (take it from the tool result; never build or guess a URL):

| Source | Link to use |
|---|---|
| Outlook email (broker notes, digests) | `webLink` from outlook_email_search |
| Notion page or call note | the page URL |
| AlphaSense broker note or expert call | the document URL the AlphaSense tool returns |
| Transcript, filing, slides (Quartr, srs_documents, EDGAR) | the document URL returned; for SEC filings the EDGAR URL |
| FactSet data | the audit-table link (call with `audit: AUDIT_TABLE`) |
| Visible Alpha, YipitData, other vendor portals | the portal link exactly as returned |
| OneDrive / SharePoint PDF | the file's web URL |
| Web page, X post, Substack | the page URL |
| Supabase research_evidence row | `SB #id`, plus the link of the row's original source above |

- **No link available:** name the original exactly so it can be found (sender, subject or title, date) and write **(no link)**. Do not drop the source.
- **Derived numbers** (revisions, growth rates, gaps you computed): say how they were computed in the drill-down and link the input data. In HTML, a derived number opens its formula trace on click (section 8.4).
- **Stale sources:** an estimate or datapoint older than **6 months** carries a **>6m old** tag wherever it appears.
- **By medium:** chat and Notion put the link on the source text; HTML pages make the Source column a link (`link: "sourceUrl"` in the template), show the full chain with **Open original ↗** in the expanded row, and list every input with its link at the bottom; email drafts link the source text.
- Links open in a new tab and must not trigger the row's expand click (the templates handle both).

## 6. Succinct first, click to double-click

Every medium has a visible layer and a drill-down layer. Bobby opens detail; he never has to scroll past it.

| Medium | Visible layer | Drill-down layer |
|---|---|---|
| Chat / markdown | Takeaway, callouts, rated section headers with 2-4 bullets | A final `### Detail` block per section, or offer: "Say *detail on X* for the full table." |
| Notion | Takeaway + callouts at top; H2 toggle headings only (collapsed page shows only H2 sections) | Sub-toggles nested inside each H2 (tab-indented), tables and evidence inside |
| HTML / dashboard | Takeaway banner, KPI tiles with dots and Δ, summary table | Click a row or card to expand detail; click a KPI to filter the table to it |
| Email | Takeaway + callouts + rated sections, ≤1 screen | Link to the full page |

In HTML, let Bobby set the density himself (both templates do this):
- **Full / Compact toggle** in the header (Compact hides secondary columns, or rows such as y/y growth and SRS vs Street).
- **Hide any row** with a small **×** on hover; hidden rows collapse into one **"N hidden rows · show"** line at the foot of the table.
- **Collapsible sections** (click the section title).
- The page **remembers** density, hidden rows and collapsed sections between visits (localStorage).

Earnings exception (Bobby, 2026-10-22): Notion earnings pages keep only the navigation toggles Earnings → quarter/date → Chat, and inside Chat the full summary is one continuous read with headings, bullets and tables, no internal toggles.

## 7. Tables and charts (interactive)

**Where it goes:** an interactive view for Bobby is built inside **Bobby Tech Daily** (https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc) as a tab, sub-tab or view, following `tech-daily-standard` (rating buttons on every datapoint, reads the page database live), or in the calling skill's own destination (its Notion page, apps.srsinvest.com). Do not publish a standalone artifact unless Bobby asks for one. Inside Tech Daily, use its components and rating group; the templates below supply the behaviour and look to match.

**Pick the template** (copy it rather than writing controls from scratch):

| Template | Use for | Edit blocks |
|---|---|---|
| `assets/interactive-table.html` | one row per item: datapoint lists, screens, comps, catalysts | `CONFIG`, `COLUMNS`, `DATA` |
| `assets/model-table.html` | periods across: models, estimate tables, quarterly reviews, SRS vs Street (section 8) | `CONFIG`, `METRICS`, `SECTIONS` |

In `interactive-table.html`:
- `CONFIG.callouts` holds the ranked callouts and `CONFIG.inputs` the linked source list;
- `chart: null` drops the chart; `wrap: true` lets a long text column wrap;
- each column takes `def` (hover definition), `kind` (where its numbers come from) and `secondary: true` (hidden in Compact);
- a row can override one cell's kind with `_kind: {key: "srs"}`;
- `staleKey` names the date column checked for the **>6m old** tag.

Required behaviour, all of which the templates already do:

1. **Fixed headers** - column headers stay visible while scrolling down (`position: sticky; top` under the filter bar).
2. **Frozen first column** - the name/ticker column stays visible while scrolling right.
3. **Fixed horizontal filter bar** - one row of controls across the top, left to right, pinned while scrolling, so filters are never a scroll away.
4. **Multi-select filters** on every categorical column (ticker, sector, rating, source, date bucket) - pick any combination; chips show what is active; one-click Clear.
5. **Sort** on every column by clicking the header (asc / desc / off, numeric- and date-aware), with an arrow showing the active sort.
6. **Search box** across text columns and a live **"showing N of M"** count.
7. **Rating column with dots** and a rating multi-select (Very Positive ... Very Negative).
8. **Colour by sign** on change columns: green positive, red negative; ⚡ and amber row for inflections.
9. **Expandable rows** for detail (click row → detail panel with the full source chain and **Open original ↗**).
10. **Charts follow the same filters**: the chart redraws from the filtered rows; legend items toggle series; hover shows exact values with dates.
11. **Source links** on every row, callout and input; **Inputs read** list at the bottom.
12. **Hover definitions on row and column labels** - what the metric is, where it comes from (company / Street / SRS / calculated, and the source) and, for calculated rows, the formula in plain words.
13. **Excel export** - an **Excel ⤓** button that exports the underlying numbers (not the formatted text). It falls back to CSV if the Excel library does not load.
14. **Provenance colours and legend** (section 8.1), **>6m old** tags, **Full / Compact** density and **hideable rows** (section 6).

Items 1-6 (filter bar, multi-select, search, count) are in `interactive-table.html` only. A model table is navigated by section and period instead.

**Chart craft.** Form, palette and axes follow the `dataviz` skill; where a page goes on Tech Daily or apps.srsinvest.com, `tech-daily-standard` and `apps-dashboarding` add their own rules (rating buttons, destination). On top of that:
- **Chart choice:**
  - trends over time → line with the inflection annotated;
  - change vs bar → diverging bar (green/red);
  - mix → stacked bar;
  - levels by period ($, GW, units) → bars;
  - margins and growth rates (%) → lines;
  - never pie.
- **Chart above its table.** When a chart and a table show the same series, put the chart directly above the table in the same block, with each bar or point lined up over its period column.
- **Label totals** above stacked bars. Label individual bars only where the bar is tall enough to read the label; never label lines that sit over bars.
- **Series picker** (tick boxes plus All / None) above any chart with 3+ series, kept in sync with legend clicks, plus a **Show all** button once anything is hidden.
- **Street on charts**: a purple Street bar next to the SRS bar on unstacked charts; a dashed purple line over stacked bars.
- `model-table.html` does all five: set `chart: {ids, stack, street}` on a section.

Static media (Notion, email, PDF) cannot filter: there, sort the table by the most useful column (rating, then size of change), keep the dot column first, and link to the interactive page if one exists.

## 8. Models and estimate tables

Applies to any page or table that mixes reported numbers, consensus and our own estimates: industry models, quarterly reviews, operating comps, supply/demand models, Quick Val, vs-Street views. The reader must see at a glance **what kind of number each cell is, how it was built, and how far to trust it.**

**Start from `assets/model-table.html`.** Copy it and replace `CONFIG`, `METRICS` and `SECTIONS`; it already does everything in 8.1-8.7.
- Each metric takes `reported` (company actuals), `srs` (our inputs), `formula` (calculated from other metric ids; `prev(x)` for the prior period), `link: true` (from another tab) and `street` (Visible Alpha as `VA`, or brokers with `asof`, `url`, `values` and dated `history`).
- `CONFIG.lastActual` sets the A/E split. `CONFIG.asof` is the clock for revisions and the 6-month stale test.
- SRS edits, the change log and excluded sources save to localStorage. Inside Tech Daily, swap `storeGet` / `storeSet` for the page database so edits are shared.

### 8.1 Colour each number by where it comes from

Every number cell is coloured by provenance, with the key shown in the page header:

| Type | Meaning | Colour (text) |
|---|---|---|
| **Company disclosed** | reported actual or company guidance | black / ink |
| **Street** | consensus (Visible Alpha) or average of broker estimates | purple |
| **SRS estimate** | our input or assumption | blue |
| **Calculated** | derived by a formula from other cells | grey-italic or dark grey |
| **From other tab** | carried from another tab or model | green; click jumps to the source row |

An SRS assumption the user has changed from its seed is marked (e.g. a small corner dot) so edited cells stand out. In chat and Notion, where colour is not available, tag the cell or bullet instead: **(Co.)**, **(Street)**, **(SRS)**, **(calc)**.

### 8.2 SRS vs Street on every key row

- Every forecast metric that has consensus gets a **Street row directly underneath** it, in Street colour, labelled **Street (VA)** when it is Visible Alpha consensus.
- Where the gap matters, add a **SRS vs Street %** row or column, coloured by sign.
- Hovering a Street cell shows each source behind it: broker, estimate, date, and whether it was excluded or trimmed.

### 8.3 Show Street revision direction

- Put a **▲ / ▼ next to each Street value** for the 4-week revision. Shade the arrow darker for bigger revisions (opacity scaled to size), and leave it out when the move is under 0.5%.
- The hover or drill-down shows a **week-over-week revision table for the last 12 weeks** (Street value, % change, which brokers moved) and the 12-week total.
- Clicking a Street cell opens a **Street audit**: each source's estimate by year and its date, a month-end history of the blended Street, and a revision history by broker with the reason given.

### 8.4 Click a calculated number to see how it was built

- Clicking a calculated cell opens a panel with:
  - the value, period and **"Calculated"** tag;
  - the **formula in plain words** (e.g. *AI capex = AI GW × capex per GW*);
  - a table of its **direct inputs** with value, period and type (Company / SRS / Street / Other tab).
- The inputs are **highlighted on the page** while the panel is open. Clicking an input jumps to its source row, and a **trace ›** link on any calculated input opens that input's own trace.
- Static media: give the formula and inputs in the detail layer (section 5, Derived numbers).

### 8.5 Show how reliable each source is

- **Stale**: tag any estimate older than **6 months** **>6m old**. Say whether it still counts in the Street average.
- **Track record** (when vintages and actuals allow): show each broker's average error versus reported results and its average gap versus the other brokers. The hover on a row names the **most reliable sources** for that metric. (The template shows freshness and vintage count; add the track record when the data has actuals to test against.)
- Let the reader **untick a source** to drop it from the Street average, and say which method is in use (simple average, trim outliers, adjust for bias).
- In chat and Notion, carry this as a label: **(UBS, 2026-05-02, >6m old)**, **(best track record on this metric)**.

### 8.6 Audit trail on our numbers

Every change to an SRS estimate is logged with **date, from, to and reason**. The log shows in the cell's drill-down, so Bobby can see how and why our number moved, the same way he sees Street revisions.

### 8.7 AI sense-check boxes

When a page asks Claude to comment on a number, the answer is short (under 170 words) and always uses these headings, in this order:
- **Verdict** - too high / too low / about right, plus the number it should be (one figure with unit).
- **Why** - 2-3 bullets naming the component most likely wrong.
- **Datapoints** - 2-3 bullets citing specific datapoints from the page.
- **Street** - which estimates look wrong and why (scope, stale, basis), or "Street looks consistent".

It may cite only sources on the page and never invents one. Put the box in a collapsible panel with a Run / Refresh button (`CONFIG.insights: true` in the model template).

## 9. Example

Input: notes that NVDA data-center revenue grew 66% y/y vs 56% last quarter, gross margin fell 80bp, and the Q4 guide is 4% above consensus.

Output:

🟢🟢 **Takeaway: Very Positive.** **Data-center growth re-accelerated to +66% y/y** and the **Q4 guide is 4% above Street**; the **80bp GM dip** is the one blemish.

**Key callouts**
- 🟢🟢 **⚡ Inflection: DC revenue +66% y/y ▲ from +56% (+10pp accel)** - first acceleration in 3 quarters | [NVDA 3Q27 call, **2026-11-19**](transcript link)
- 🟢 **Q4 guide 4% above consensus** | [Company guide](transcript link) vs [Visible Alpha, **2026-11-18**](VA link)
- 🔴 **GM ▼ 80bp q/q** on new-platform ramp costs | [NVDA 3Q27 call, **2026-11-19**](transcript link)

## Growth - 🟢🟢 Very Positive
...

**Inputs read:** [NVDA 3Q27 transcript (Quartr, 2026-11-19)](transcript link); [Visible Alpha consensus (2026-11-18)](VA link).

## 10. Final check before sending

Go down this list; fix any miss before the output goes out.
- Anything that reports what a source said is an Output card (takeaway line, variable-led bullets, source line)?
- Takeaway first, with rating word + dots?
- Every section header rated; every bullet and table row dotted?
- Inflections flagged ⚡ and leading the callouts; key metrics show level + change + accel/decel?
- Bold-only skim tells the story; dates YYYY-MM-DD; numbers have units and comparisons; one decimal max; periods marked A/E; "Data as of" shown?
- Visible layer fits on about one screen; the rest is collapsed / expandable; HTML has density toggle and hideable rows?
- Interactive views built inside Tech Daily (or the calling skill's destination), not as a standalone artifact, starting from the right template?
- Tables and charts: sticky headers, frozen first column, fixed horizontal filter bar, multi-select, sort, search, count, filtered chart, hover definitions, Excel export; chart above its table and aligned; stack totals labelled?
- Models and estimate tables: every cell coloured or tagged by where it comes from; Street row under each forecast; Street revision arrows; calculated cells trace to their inputs; stale (>6m) sources tagged; SRS changes logged?
- Every point sourced (primary | secondary | date) with a link that opens the original, or the exact document named with (no link)?
- Inputs read listed, each linked?
