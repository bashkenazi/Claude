# Today and Stocks prototype (Bobby Tech Daily redesign, step 3)

Prototype of the Today tab and the Stocks tab in the summary-first pattern of the AI overview: ranked 24-hour changes
across the Tier 1 names, a portfolio board (stance, conviction, moves, next print, evidence sparkline, impact-weighted
balance, unread count) and a page per name. Sources and dates on every line; per-viewer read tracking at
`data/users/<id>/td_read`.

- Prototype page: https://claude.ai/artifact/PYkJSUtpA7YY3MGkoHnu9e (static snapshot; daily moves as of the Nov 30 close)
- Inputs: the data block embedded in Tech Daily (stocks, evidence index, daily moves, market read, upcoming prints),
  page-db `thesis_watch` (read only), Supabase `research_evidence` for the Tier 1 research ids (30 days).
- `build.py` expects those inputs as JSON in its working folder (see the script); `parts/` holds the page's style and body.
- Nothing is hand-written: rankings and balances are computed; text is copied from thesis pages, desk notes and datapoints.

Known gaps: Tier 1 names stand in for "my names" (not stated on the page); no AAPL price; FRMI and INFY have no datapoints
in the last 7 days; the Outstanding list is not included. Not yet wired into the live page.
