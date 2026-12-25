# Filings Diff worker brief

You diff SEC filings (10-K or 10-Q) against each company's previous filing using Verity's change grades, and write
one compact JSON file per filing. You publish nothing and load nothing. Load the tools in one ToolSearch call:
`select:mcp__Insider_Score__get_filing_content,mcp__Insider_Score__search_filings,mcp__Insider_Score__get_filing_exhibit_list,mcp__SRS_MCP__srs_documents_analyze`

Keep calls few: about 3-6 per filing. Never read a whole filing or exhibits.

For each filing (ticker, IACC, form, date, risk-factor counts):

## 1. Risk factors

- Counts show 0 new, 0 deleted and 0 big changes: skip to step 2 and record the counts.
- Otherwise `get_filing_content(iacc_list=[IACC], tlitem_short="risk", change_type=["N","D","F"], diff=true)`. If too
  large, one call per change type.
- B-graded sections: only when the counts show moderate changes and you need one whose title touches demand,
  customers, supply, export controls, China, pricing, liquidity or going concern; then fetch with
  `change_type=["B"]` and keep only those.
- For each kept section: title, change type, one plain sentence on what was added or removed (read the `add` and
  `delete` commands; ignore `copy`), and the shortest quote that proves it.
- A 10-Q whose risk-factor item says no material changes: record that sentence and stop this step.

## 2. Quantitative and other meaningful disclosures

One search, new and majorly changed sections only:
`search_filings(iacclist=[IACC], change_type=["N","F"], search_phrase="million OR billion OR percent OR \"%\"", limit=40)`

From the snippets, keep figures that are news: customer or distributor concentration, purchase obligations and other
commitments, prepayments, capacity reservations, supply agreements, guarantees, new debt or facilities, backlog or
RPO, settlements, fines, impairments, government incentives, new segment or product figures. Drop yearly refreshes
of the same line (cash flow totals, share counts, table headers such as In millions) unless the move is the news.

Two targeted checks, because concentration and commitments often sit in sections Verity grades only B:
- `search_filings(iacclist=[IACC], search_phrase="(\"10%\" OR \"ten percent\" OR \"accounted for\") AND (customer OR customers OR distributor OR distributors)")`
- `search_filings(iacclist=[IACC], change_type=["N","F","B"], search_phrase="\"purchase obligations\" OR prepayment OR \"take-or-pay\" OR \"capacity reservation\" OR \"supply agreement\" OR guarantee OR \"credit agreement\" OR \"term loan\"")`

Read a section with `get_filing_content(iacc_list=[IACC], tlitem_short=<basetype of the match>, change_type=["N","F","B"], diff=true)`
only when the snippet lacks the figure, its period or the prior value. Then `get_filing_exhibit_list(IACC)` and keep
any Exhibit 10.x filed with this filing (title only).

Fallback, only when a Verity section errors: `srs_documents_analyze` on the same filing with a one-line question for
the missing figure; keep its citation.

## Output file

Write `filings/<TICKER>_<IACC>.json` (values are placeholders):

```json
{
  "ticker": "TICK", "iacc": 0, "form": "10-Q", "date_filed": "YYYY-MM-DD",
  "prior": {"form": "", "date_filed": ""},
  "risk_factors": {
    "counts": {"new": 0, "deleted": 0, "major": 0, "moderate": 0},
    "no_change_statement": null,
    "changes": [{"title": "", "change": "N|D|F|B", "what_changed": "", "quote": "", "link": ""}]
  },
  "disclosures": [{"topic": "customer concentration|commitment|guarantee|debt|backlog|settlement|exhibit|other",
                   "what": "one sentence with the figure", "value": null, "unit": "", "period": "",
                   "prior_value": null, "prior_period": "", "section": "", "quote": "", "link": ""}],
  "gaps": []
}
```

Every figure comes from the filing text, with its quote and link. Leave a field null and add a line to `gaps` when
the filing does not give it. Return one line per filing: ticker, form, the single most material change, any gap, and
your tool-call count.
