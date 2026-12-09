# Proposed change to `earnings-review` — new Part B section "Strategy & Product Map"

Not applied yet. Apply to the private `earnings-review` SKILL.md once the SNOW draft is accepted.

## 1. New workflow step (insert as §5a, before the Key Metrics table)

### 5a. Strategy & Product Map (Part B)
What the company is trying to do, and how each product serves that aim. The section is kept as a rolling toggle and refreshed each quarter.

**Sources, in this order:**
1. Latest 10-K or annual report (Business section)
2. Latest investor/analyst day transcript and slides
3. Current earnings call and slides
4. Any conference transcript since the print

All four come from `srs_documents` (Quartr); the call is already pulled in §2. Run one `srs_documents_analyze` call over these documents. Use web search only to explain what a product does in plain English, or for launch and GA dates the filings lack. Cite web sources by link.

**First run (no rolling toggle yet):** build the full section.
- **Strategy in one paragraph.** State the aim in management's words, as short verbatim quotes with citations. Include the flywheel or pillars, and what the company says it will *not* do.
- **The stack.** One table, ≤6 rows: Layer | Strategic job | Products. It shows how the products connect, bottom to top. Add one line on which layer actually gets billed.
- **Product map.**
  - Columns: Product | What it does (plain English) | Strategic role | Budget it targets / displaces | Status & traction.
  - Cover every named product family, with acquisitions folded in.
  - Put de-emphasized products in a last row.
  - Give monetization once above the table, unless it differs by product.
  - Status & traction = GA or preview with the date, plus the latest disclosed adoption metric, cited. Write "not disclosed" where there is none; never estimate.
- **GTM and partnerships.** 3–5 bullets, only where they serve the strategy (hyperscalers, model providers, channel, largest deal).
- **Strategy → numbers.** One table: Strategic bet | KPI to track | Latest. These KPIs feed the Key Metrics rows (§5).
- **Investor read / open questions.** 3–5 numbered items, each tied to a number or a quote.

**Rolling update (every later quarter):**
- Read the prior toggle. Re-check only the current call, conference transcripts since the print, and any new 10-K or investor day.
- Update the Status & traction cells.
- Add new products (★) and mark dropped or de-emphasized ones (○).
- Write a **What changed this quarter** block of 2–5 bullets covering renames, new or retired products, emphasis shifts, new partnerships and new disclosed metrics. If nothing changed, write "no change in strategy".
- Do not rewrite the strategy paragraph unless management changed the framing; if it did, say so and quote both versions.

**Rules:**
- Plain English: a generalist PM should understand what each product does without knowing the jargon.
- Verbatim only inside quotation marks.
- Product revenue is "not disclosed" unless the company gives it.
- Desk or analyst claims (e.g. a competitor's run-rate) are labelled with who said them.

## 2. Page layout: Part B order becomes
8. **Strategy & Product Map** (new; the full version on the first run, otherwise What changed this quarter plus the updated product map)
9. Key Metrics — last 5 quarters
10. Thesis Tenet Tracker
11. Call Notes
12. What's Changing
13. Key Questions
14. Datapoints

## 3. Publish: add a rolling toggle
Under Earnings, beside **Key Metrics (rolling)** and **Thesis Tenet Tracker (rolling)**, add **Strategy & Product Map (rolling)**. Replace its contents each run. The quarter toggle keeps only the What changed this quarter bullets and the product-map table as of that print.

## 4. Checklist line
- [ ] Strategy & Product Map: strategy in management's words (cited); every product family in the map with what-it-does, role, budget displaced, status & traction (or "not disclosed"); de-emphasized products listed; What changed this quarter written (or "no change in strategy")

## 5. Precedence note
This step adds layout only. It does not change datapoint admission. Product launches and adoption metrics from the call still go through the Datapoint Filter in §9 as usual.
