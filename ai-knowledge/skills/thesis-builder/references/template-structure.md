# Thesis - Revised page template

Modeled on **Kioxia Thesis - Revised** (`3b0a883333de81838c72d099e8e5221c`), the cleanest live
Revised page as of 2026-11-02, with the Contacts section taken from **INTC Thesis - Revised**
(`3c4a883333de817abab8ec4352b17816`). When in doubt about a layout detail, `notion-fetch` the Kioxia
page and copy what it does.

## Syntax (Notion-flavored Markdown)

- Section = `<toggle heading="h2">` with the section name as the first line. Only these H2 toggles
  are visible when the page is collapsed.
- Everything inside a section is a nested `<toggle>` whose first line is the **bold** title, then a
  blank line, then the body (bullets, tables, deeper `<toggle>`s).
- Never use `<details>`/`<summary>` or `## Heading {toggle="true"}`: the current Notion spec saves
  `<details>` as literal text, and a plain `##` heading cannot hold children.
- No blank line directly after an opening tag or before a closing tag (it becomes stray whitespace).
- Tables are pipe tables; escape `|` inside a cell as `\|`.
- Escape every `$` as `\$` and `~` as `\~` (Notion reads `$...$` as inline math, so "$7.3B ... $8.4B"
  would render as an equation), and a literal `<` that isn't a tag as `\<` ("\<20%").

## Section order (canonical, per the feedback page 2026-08-05)

Glossary → Business Description → What Matters → Thesis → Questions → Data Points → Earnings →
Valuation → Metrics and Disclosures → Data Sources → Contacts → Old → footer.

Every section exists. Leave one out only when there is genuinely nothing for it. Never leave an empty shell.

## Skeleton

```
<toggle heading="h2">
Glossary

<toggle>
<b>Terms used on this page</b>

- <b>LTA</b> — long-term agreement (multi-year volume/price commitment)
- <b>ENR</b> — Siemens Energy (competitor shorthand)
</toggle>
</toggle>

<toggle heading="h2">
Business Description

<toggle>
<b>Product Description</b>

- ...
</toggle>

<toggle>
<b>Revenue Segmentation (latest quarter: % of sales, y/y, q/q)</b>

- ...
</toggle>

<toggle>
<b>Technology</b>
...
</toggle>

<toggle>
<b>Industry, TAM & Share</b>
...
</toggle>

<toggle>
<b>Competition & Competitive Advantage</b>
...
</toggle>

<toggle>
<b>Value Proposition & ROI</b>
...
</toggle>

<toggle>
<b>Customers (% of revenue, latest growth)</b>
...
</toggle>
</toggle>

<toggle heading="h2">
What Matters

<toggle>
<b>The N variables</b>

- <b>[Variable]</b> — why it moves the stock; what to watch.
</toggle>
</toggle>

<toggle heading="h2">
Thesis

<toggle>
<b>Summary Pitch — [Long/Short], [headline anchor with the number]</b>

- <b>[Driver]</b> — claim + the math that gets there (lead with the number).
- <b>Net: [stance], conviction X/10</b> — 9 if [X confirmed]; 6 if [Y].
</toggle>

<toggle>
<b>Conviction Summary — Overall X/10</b>

| # | Tenet | Conviction |
| --- | --- | --- |
| 1 | [short tenet label] | <b>X/10</b> |

- [One line: which tenets carry the position, which are exposed.]
</toggle>

<toggle>
<b>Tenet 1 — [full-sentence falsifiable stance] — Conviction X/10</b>

<toggle>
<b>[Sub-tenet A, e.g. one customer / one fab / one product — with its % of revenue or size]</b>

- 🟢🟢 <b>2026-06-24</b> | Source: SemiAnalysis | <b>[figure]</b> — [≤20-word context]
- 🔴 <b>2026-02-01</b> | Source: BlueFin | <b>[figure]</b> — [context] (SB 2988)
</toggle>

<toggle>
<b>[Sub-tenet B]</b>

- ...
</toggle>

<b>Investment read:</b> [1-2 sentences, the so-what for the position]
</toggle>

<toggle>
<b>Tenet 2 — ... — Conviction X/10</b>

- 🟢 <b>YYYY-MM-DD</b> | Source: ... | ...

<b>Investment read:</b> ...
</toggle>

<toggle>
<b>Risks / What Would Change Our Mind</b>

- <b>Increase conviction:</b> ...
- <b>Decrease conviction:</b> ...
</toggle>
</toggle>

<toggle heading="h2">
Questions

<toggle>
<b>Growth / [driver]</b>

- ...
</toggle>

<toggle>
<b>Model / Margins / Returns</b>
...
</toggle>

<toggle>
<b>Competition</b>
...
</toggle>

<toggle>
<b>Answered</b>

- [question] → [answer, date, source]
</toggle>
</toggle>

<toggle heading="h2">
Data Points

<toggle>
<b>Tenet 1 — [short label]</b>

- [full deduped set for this tenet, newest first, same bullet format]
</toggle>

<toggle>
<b>Other / Unmapped</b>

- [live datapoints that don't map cleanly to a tenet; never force-fit, never drop]
</toggle>
</toggle>

<toggle heading="h2">
Earnings

[Carried over from the source page for the last ~18 months: Key Metrics (rolling) and Thesis
Tenet Tracker (rolling) tables if present, then one toggle per quarter
("3QFY26 · 2026-10-29") with Summary / Street / Chat / Preview vs Print sub-toggles, only where
content exists. Older quarters go to Old.]
</toggle>

<toggle heading="h2">
Valuation

<toggle>
<b>Framework</b>

- <b>Earnings power:</b> ...
- <b>Multiple logic / bear SOTP:</b> ...
</toggle>
</toggle>

<toggle heading="h2">
Metrics and Disclosures

<toggle>
<b>Quarterly disclosures</b>
...
</toggle>

<toggle>
<b>Long-term targets (Analyst Day YYYY-MM-DD + updates)</b>
...
</toggle>
</toggle>

<toggle heading="h2">
Data Sources

<toggle>
<b>Sources</b>

- <b>Tier 1 (private):</b> call notes ...
- <b>Tier 2 (mgmt public):</b> ...
- <b>Tier 2 (primary diligence):</b> ...
- <b>Sell-side / social:</b> ...
</toggle>

<toggle>
<b>Lessons</b>
...
</toggle>

<toggle>
<b>Run inputs</b>

- Supabase: N subject rows (IDs ...), M competitor rows across [tickers], window YYYY-MM-DD → YYYY-MM-DD
- Quartr: N transcripts (earnings + conferences); Analyst Day: [date or none]
</toggle>
</toggle>

<toggle heading="h2">
Contacts

<toggle>
<b>IR</b>

- [Name] — [title] — [phone] — [email]
</toggle>
</toggle>

<toggle heading="h2">
Old

<toggle>
<b>Superseded / >18 months</b>

- [preserved as-is, not re-polished]
</toggle>
</toggle>

---

Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)
```
