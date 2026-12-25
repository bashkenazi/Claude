---
name: "analyst-day"
description: "Analyst Day deep-dive extraction skill for Bobby Ashkenazi (SRS Investment Management). Ingests an Analyst Day slide deck and transcript, extracts all quantitative forward-looking data (financial targets, TAMs, product growth rates, margin frameworks, revenue model inputs), and publishes a structured Notion page under the Anthropic Output parent. Optionally pulls up to 3 prior years of Analyst Days and produces a year-over-year delta section highlighting new targets, raised/lowered figures, and tone shifts.\nAlways use this skill when Bobby says \"run the analyst day\", \"pull the analyst day for [ticker]\", \"extract the analyst day\", \"what did [company] say at their analyst day\", \"model the analyst day for [ticker]\", \"compare this analyst day to last year\", or any phrase implying he wants to extract quantitative data from a company's Analyst Day presentation or transcript. Also trigger when Bobby provides a ticker + date and asks what targets or guidance was provided.\n"
---

# Analyst Day Extraction Skill

## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads until the final output is delivered. It is an **estimate** (the chat environment exposes no token meter), so always label it "est." and never present it as exact.

- **Tool calls (N):** count every tool call: MCP tools, Outlook/Notion/Slack, search/fetch, bash, file and skill reads.
- **In:** for every tool result and every file or skill read, add its approximate size in tokens: characters ÷ 4 for prose, characters ÷ 3 for tables, JSON or number-dense output. Use any size the tool reports (bytes, characters); otherwise estimate from length.
- **Out:** add the approximate size of everything written: tool inputs (page bodies, SQL, JSON, file contents) plus chat replies.
- Round to the nearest 1k (use 0.1k under 10k).
- **Report it** in the timestamp footer and as the last line of the chat reply: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`. If this skill otherwise has no footer, add this line at the end of its output.
- **Multi-turn runs** (a confirm or "continue" step): carry the tally forward and report the cumulative total.
- **Sub-step runs:** if this skill is being run inside another skill, do not print a separate line; the parent skill's tally includes this work.

## Purpose

Extract all quantitative, forward-looking, and market-sizing data from a company's Analyst Day
(also called Investor Day, Capital Markets Day, or similar) and publish a clean, model-ready
Notion page. Optionally compare to prior years.

---

## Step 0 — Read standing rules from Notion

Before doing anything else, read the Notion feedback page to load any standing rules that may affect behavior:

- Feedback page: **OpenClaw Agent Feedback** `33aa883333de817c853ef25feefea41d` (single consolidated feedback page)
- Read "Global Feedback to be read by every agent" and the "Analyst Day Feedback" toggle
- Use the Notion MCP `notion-fetch` tool with this page ID
- Read all toggles relevant to the Analyst Day skill and apply any rules found; they override defaults

---

## Step 1 — Clarify Inputs

Before doing anything, confirm:
1. **Ticker / company name**
2. **Analyst Day date** (if not provided, search for the most recent one)
3. **Prior year comparison?** — Default: go back up to 3 years. Ask if not specified.

If the user has already provided these, skip asking and proceed.

---

## Step 2 — Acquire Presentation (Slides)

Try the following in order, stopping as soon as you have the deck:

1. **IR website** — Search `"[company name] investor day [year] presentation slides filetype:pdf"` or navigate to `[company IR URL]/events` or `/presentations`.
2. **SEC EDGAR** — Search for 8-K filings around the event date; exhibits often include the deck.
3. **Web search** — `"[ticker] analyst day [year] slides PDF"` — look for direct PDF links from the company or major financial news outlets.
4. **Fallback** — If nothing is found after 3 attempts, tell Bobby: "I couldn't locate the slides — please upload the PDF and I'll proceed."

When you find the deck, note the source URL. Use `web_fetch` to retrieve the PDF content.

---

## Step 3 — Acquire Transcript

Try the following in order:

1. **Seeking Alpha** — Search `site:seekingalpha.com "[company name] analyst day [year] transcript"`.
2. **Bloomberg / Reuters / CNBC** — General web search for transcript.
3. **IR website** — Some companies post transcripts directly.
4. **Fallback** — If no transcript is found after 3 attempts, tell Bobby: "I couldn't find the transcript online — if you have it, please upload it and I'll incorporate it."

Transcripts add significant color to numbers (management tone, caveats, confidence level). If only slides are available, note this limitation in the output.

---

## Step 4 — Extract Quantitative Data

Read the slides and transcript carefully. Extract **only** the following categories. Do not include analyst opinion, sell-side commentary, or boilerplate language. Every data point must come directly from management.

### 4A — Financial Targets & Guidance
- Revenue targets (total and by segment), with timeframe
- EPS / earnings targets or frameworks
- Gross margin, operating margin, EBITDA margin targets
- Free cash flow targets or conversion rates
- CapEx plans or ranges
- Dividend / buyback targets

### 4B — Market Sizing (TAM / SAM)
- Total addressable market figures, by segment or product category
- Serviceable addressable market where stated
- Market share targets or current share levels
- Geographic market sizing where relevant

### 4C — Product & Segment Growth Rates
- Named product lines or segments with growth rate guidance (CAGR, YoY, or multi-year)
- Unit economics where disclosed (ASPs, attach rates, utilization rates)
- New product ramps with timelines or sizing

### 4D — Revenue Model Inputs
- Pricing commentary (increases, decreases, mix shift)
- Volume drivers (units, seats, customers, contracts)
- Mix dynamics (high-margin vs. low-margin segments)
- Cyclical or secular growth tailwinds cited by management
- Key KPIs management uses to track the business (bookings, backlog, RPO, NRR, etc.)

### 4E — Cost & Margin Drivers
- Gross margin walk (drivers of expansion or compression)
- Operating leverage commentary
- R&D, SG&A as % of revenue targets
- Restructuring, headcount, or footprint plans with financial impact

---

## Step 5 — Format Output

Structure the extracted data as follows. Use **plain bullet points and tables** — no prose paragraphs.

### Output Structure

```
## [Company Name] — Analyst Day [Date]
Source: [slide deck URL] | [transcript source or "Transcript: User-uploaded"]

---

### Financial Targets
[Bullet points — one fact per bullet. Format: metric | timeframe | value | any caveat]

Example:
• Revenue: $X–$Y by [year] ([Z]% CAGR from [base year])
• Gross margin: ~XX% target by [year], up from XX% today
• Free cash flow conversion: ~XX% of net income

---

### Total Addressable Markets
[Bullet points or table]

| Segment | TAM | Year | Source / Basis |
|---------|-----|------|----------------|

---

### Product / Segment Growth Rates
[Bullet points or table]

| Product / Segment | Growth Rate | Type (CAGR/YoY) | Timeframe | Notes |
|-------------------|-------------|-----------------|-----------|-------|

---

### Revenue Model Inputs
[Bullet points — pricing, volume, mix, KPIs]

---

### Cost & Margin Framework
[Bullet points]

---

### Management Tone & Key Themes
[3–5 bullets capturing the overall narrative, confidence level, and any notable hedges or
areas of emphasis. Pull direct quotes sparingly — only when a quote materially captures
the tone better than a paraphrase.]
```

Keep every bullet concise. If a number has a range, show both ends. Always include the timeframe.

---

## Step 6 — Year-over-Year Comparison (if prior years requested)

Repeat Steps 2–5 for each prior year (up to 3 years back). Then produce a delta section:

### Delta Section Structure

```
## Year-over-Year Changes: [Ticker] Analyst Days ([earliest year] → [latest year])

### 🆕 New — Items that appear for the first time this year
• [metric / segment / target not mentioned in any prior year]

### ⬆️ Raised — Targets increased vs. prior year
• [metric]: [prior value] → [new value] (+ commentary on what drove the change)

### ⬇️ Lowered — Targets decreased vs. prior year
• [metric]: [prior value] → [new value] (+ commentary)

### ➡️ Unchanged — Reiterated with no material change
• [metric]: [value] (held from [year])

### 🗣️ Tone Shifts
• [2–4 bullets on what management emphasized MORE vs. LESS vs. prior years.
  Note any new risks, new growth narratives, or reduced confidence in prior themes.]
```

If a metric was first disclosed 2 years ago and raised last year and raised again this year,
show the full progression: `$X (2022) → $Y (2023) → $Z (2024)`.

---

## Step 7 — Publish to Notion

Post to Notion under the **Anthropic Output** parent page (`33ba883333de80a6ab40d2ed18985f31`).

Page title format: `Analyst Day — [TICKER] — [Date]`

If a prior-year comparison was run, include all years on the **same page** with the delta
section at the top (most actionable content first), followed by each year's full extraction
in reverse chronological order (most recent first).

Use the Notion MCP (`mcp.notion.com/mcp`) to create the page. Structure:
- Use **heading_2** blocks for each major section header
- Use **bulleted_list_item** blocks for all bullets
- Use **table** blocks for TAM and product growth tables
- Use **divider** blocks between years

After publishing, share the Notion page URL with Bobby in chat.

---

## Notes & Edge Cases

- **No transcript available**: Proceed with slides only. Flag in the output header: `⚠️ Transcript not available — slides only`.
- **Virtual/webcast events**: Transcripts are often available on SA or the IR site within 24–48 hours. If Bobby runs the skill shortly after the event, note this and offer to re-run once the transcript is posted.
- **Multi-day events**: Some companies run 2-day analyst days. Treat each day's materials as part of the same event. Combine into one output.
- **Slide deck not publicly posted yet**: Tell Bobby and offer to proceed with transcript alone if available.
- **No financial targets disclosed**: Some analyst days are product-focused without hard targets. If so, note this prominently and still extract all market sizing and qualitative frameworks.
- **Non-US companies**: Some companies hold Analyst Days with materials in another language. Use translated content where available. Note the language of source materials.
