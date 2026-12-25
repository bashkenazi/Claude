# Storing pitches on the Bobby Tech Daily Stocks tab

Bobby Tech Daily: https://claude.ai/artifact/4WAMJK6NEWt1dqETwd2Zcc (slug 1c5dbf57-f845-4522-a1af-9ad046ecd7b9). Each company page on the Stocks tab shows extra sub-tabs from the `stock_deep` collection; the page listens live, so writing the document is enough (no republish).

- Doc id = the company's Stocks key (e.g. TSM, 000660-KS, 285A-JT, 3037-TT, 2383-TT, ANTH). Database ids cannot hold spaces; the page matches docs by ticker, Bloomberg ticker or Stocks key. Find keys in the page data (`D.stocks.companies[].key`).
- The pitch is one tab: `{"key": "pitch", "label": "Elevator pitch", "blocks": [...], "dp_rx": "."}`. Route: `#stocks/<KEY>/dd-pitch`.
- Blocks: `h`, `p`, `note`, `ul` (items `{d, h}`), `table` (`cols`, `rows`), `toggle` (`title`, `b`). HTML-escape text; only `<b>` and links allowed. Use 🟢 / 🔴 at the start of a bullet for direction, and keep every bullet over 40 characters so the shared rating buttons attach.
- Other skills keep tabs in the same document (deep, tenets, insiders_sell, init*). Read it first (db_get), then `update` with the full `tabs` array (existing tabs unchanged, pitch tab replaced or appended) and `ifVersion`. A new document gets `set` with ticker, title, as_of, source {kind: elevator-pitch, url: thesis page}, tabs.
- Re-running a pitch replaces only the `pitch` tab and the as_of date if the document is pitch-only.
