# Live SQL

Live SQL is the default, and the preferred way, for any page whose data is in Snowflake. The page keeps one `.sql`
file per query. Each time someone opens or reloads the page, the proxy runs the queries and the page draws the new
rows. No job, no JSON file to write, and the rows never pass through the conversation.

- A table that a repo workflow loads is read the same way: the page queries it, and its sidecar names that workflow
  (Publishing, below).
- A publish job that writes JSON is still right when the rows need processing a query cannot do, when the page is
  emailed by Dashboard Subscriptions and each email must carry the latest load (a subscription reads the cached rows
  and never runs a query), or when the user asks for a scheduled publish job (`references/workflow.md`). Leave a page
  a workflow already publishes as it is unless the user asks to move it to Live SQL.
- Data that is not in Snowflake goes in JSON files beside the page (`references/publishing.md`).
- A dataset too big to load whole is filtered in the query with a parameter (below), never loaded whole and
  filtered in the browser.

## What goes where

```
<page folder>/
  index.html
  index.html.srsdoc
  sql/kpi.sql
  sql/games.sql
```

- One file is one read-only statement. It starts with `SELECT` or `WITH`.
- A file name matches `^[a-z0-9][a-z0-9_-]{0,63}$`. A page has at most 20 files.
- The page reads `sql/<name>.json`. That file never exists in the bucket. The proxy answers it from a cache.
- A file cannot read another file's result. Put logic shared by several pages in a Snowflake view.
- The page must be the `index.html` of its own folder.
- The check refuses `CALL`, `PROCEDURE`, `IDENTIFIER(`, `TO_QUERY`, `EXECUTE IMMEDIATE`, `SYSTEM$`, `RESULT_SCAN`,
  `QUERY_HISTORY`, the `->>` flow operator and any statement that changes the session (`USE`, `SET`,
  `ALTER SESSION`). A bare `?` is refused too.
- Fully qualify every table (`DB.SCHEMA.TABLE`).

## The page

Load the script, then make one `load()` call that names every file the page shows.

```html
<div data-srs-snowflake-status>Loading...</div>
<div id="kpi"></div>
<div id="games"></div>
<script src="/~srs/snowflake/v5/snowflake.js"></script>
<script>
  SRSSnowflake.load(["kpi", "games"], function (d) {
    drawKpis(d.kpi.rows);
    drawGames(d.games.rows);
  });
</script>
```

- Use `/~srs/snowflake/v5/snowflake.js`. Older versions stay for old pages, but they do not refresh on open.
- `draw(d)` gets one entry per file: `{status, error, generated_at, columns, row_count, rows}`. `rows` is always an array.
- `draw` runs on the first answer and again when a file's result changes. It must be safe to run twice.
- `load()` also returns a Promise of the first results.
- A file's `status` is `fresh`, `refreshing`, `pending`, `stale-failed`, `failed`, `throttled` or `unavailable`.
  `stale-failed` still carries the last good rows. Show a message for `failed`, `throttled` and `unavailable`, and
  show `Running...` for `pending`.
- Row keys are UPPERCASE. Snowflake returns an unquoted column name in upper case. Write `row.TICKER`, not
  `row.ticker`, or quote the alias in the SQL.
- Two columns with the same name fail the file. Alias one.
- Colour and layout follow the theme as for any page (`references/dashboard-patterns.md`).

### The first `load()` is the open

The page's first `load()` call is the page opening, whenever it comes, and so is any `load()` made before that call's
turn ends. The proxy runs the queries for those calls. Every later call is an in-page change.

- Make every `load()` the page needs at open together, in the same turn as the first: no `await` between them.
- A later `load()` reads cached rows and runs the query only when the combination has no cached rows. A tab or card
  that loads its SQL on a click therefore shows cached rows, not a fresh run.
- So load every file the page shows at open, even a hidden one that waits for a click. Draw it when the click
  comes.

### The status line

An element with `data-srs-snowflake-status` shows when the data was updated, or why not. It gets
`data-srs-snowflake-state` set to `ready`, `updating` or `error`, so you can style it.

- v5 adds a small `live-sql` pill at the end of that line. The pill marks the page as Live SQL.
- Do not put "[Live SQL]" in the page's `<title>` or `<h1>`. Name the content.
- `data-srs-snowflake-pill="off"` on the element leaves the pill out. Use it only when the page shows its own mark.
- The element is optional on a framed page. The top bar shows "Updated <time>", "Updating..." or "Could not
  refresh" and a **Refresh** button. An unframed page shows only this element.
- The top bar shows no status for a page whose default view loads no SQL.

## Choices: one file per view, or a parameter

A few fixed views (tabs, metrics, a small set of segments): one file per view. Load them all at open, and switch
between them in the page with no new query.

### Big data: filter with a parameter

A page can show one slice of a dataset far too big to load whole: one ticker out of thousands, one region, one
date range. Give the file a `-- @param`, and the query returns only the slice the page asks for. Never load the
whole table to filter it in the browser: a result is capped at 10 MB, and every row goes to every viewer.

Declare the parameter in the header of the file, before the first line of SQL, and use it as `:name`.

```sql
-- @param ticker  ^[A-Z][A-Z0-9.]{0,9}$
SELECT event_date, event_type, event_title
FROM srs_mcp.earnings_feed.company_events
WHERE ticker = :ticker
ORDER BY event_date DESC
```

- The loader sends the page's own address query (`?ticker=RBLX`) to every file. The proxy keeps only the names a
  file declares and drops the rest.
- A pattern is anchored (`^...$`), at most 64 characters per value. Or give a list: `-- @param region  US | Intl`.
- A value that does not match, or a missing value, is a 400 for that file only.
- The value is bound by the runner, never pasted into the SQL text.
- A file with a parameter is not loaded when the address names none of its parameters.
- Each page may start 30 new parameter sets an hour. Over that, a set with no cache answers `throttled`. Cached
  sets keep working.
- A page whose every file takes a parameter has no status until a value is chosen.
- To change the value inside the page, write it to the address with `history.replaceState` (as for any filter,
  `references/dashboard-patterns.md`) and call `load()` again for that file. The loader sends the address as it is
  at each call. A value with cached rows is answered from the cache at once; a new value runs its query, and the
  page draws the rows when they arrive. A link to the page with `?ticker=META` opens it on that value.

A minimal live example: `general/live-sql/params-test/` has `sql/kpi.sql` with no parameter and `sql/co.sql` with
`ticker`, loaded by one `SRSSnowflake.load(['kpi', 'co'], ...)` call.

## How fresh it is

- Opening the page runs its queries, and reloading it counts as opening it. The page draws the cached rows at once,
  shows "Updating...", and redraws when the new run finishes. The only exception is a run that started or finished
  in the last 15 s, which is not repeated.
- So to see fresh data, reload the page, or press the header **Refresh** button, which runs every file again. It
  is disabled for 15 s after a run.
- An in-page `load()` (a click, a new parameter value) runs a query only when there are no cached rows, after an
  edit, or after a feeding workflow finished. Otherwise it shows the cached rows: a reload brings them up to date.
- A run that is under way is never started twice.
- A page rendered by Dashboard Subscriptions reads the cache and never starts a run, so an email carries the rows of
  the last run: the last time someone opened or refreshed the page.

## Limits

| Limit | Value |
|---|---|
| Statement time | 300 s per file |
| Result size | 10 MB (10 MiB) of JSON per file; a warning above 2 MiB |
| Files per page | 20 |
| New parameter sets | 30 new an hour per page |
| Switch reports | 20 per page view |

Aggregate in the query. Send hundreds of rows, not tens of thousands. An unchanged query that returns 0 rows after
a non-empty run keeps the last good rows and shows `stale-failed`.

## Who the query runs as

The query runs as the page's folder's tier. It never runs with more access than the people who can edit the folder.

- A page in a sector folder (`ai/`, `apac/`, `consumer/`, `general/`, `healthcare/`, `internet/`, `media/`,
  `mobility/`, `software/`) runs as `data_team`.
- A page in `s3-browser/personal/<person>/` runs as that person's tier: `data_team` for data-team and admin people,
  `analyst` for everyone else.
- Any other page under `s3-browser/` (a sector team's folder, `adhoc/`) runs as `analyst`, whoever wrote it. A query
  there that reads data-team-only tables fails.
- Live SQL runs nowhere else. In `config/`, `ops/`, `tools/` or any other folder a `.sql` is stored but never runs,
  and the upload says so.
- The sidecar's `owner` does not change the tier. It still decides who may edit the page's SQL (the owner and the
  data team), and the `.srsdoc` still names the workflows that feed the page.
- A page under `trade-ops/` runs as the `tradeops` tier. Only there can a query read `SRS_TRADEOPS`.
- No page outside `trade-ops/` can read `SRS_TRADEOPS`. A trade-ops person's personal folder runs as `analyst`.
  For desk data, build the page under `trade-ops/general/<slug>/`.
- A `trade-ops/` folder's `sql/` is served like any other page folder.
- Pages in `trade-ops/confirmations/` are not framed. They get no header status and no Refresh.
- A query that fails with "does not exist or not authorized" names a table the page's tier cannot read. Do not
  move the page to get a wider tier: tell the user, and ask the data team for a view the tier can read.

## Publishing

1. Write each `.sql` file, then the page, then the `.srsdoc` sidecar. Follow `references/publishing.md`.
2. Upload a `.sql` file with `upload` so the statement check runs at once. `upload_large` does not run it. The
   runner checks every file again before each run, so a refused file fails with a clear message.
3. Run `check` on the page. It reads the HTML only. Open the page to see the rows.
4. In the sidecar, name each Snowflake table in Inputs and say that Live SQL refreshes the page when it opens.
   In `workflows`, list a repo workflow only if it loads a table the SQL reads: when it finishes, the page's cached
   rows count as stale. Otherwise list none. Set `dashboard_type` to `static`: ADR 0015 gives a SQL page `static`
   until it has a type of its own. Never `workflow`.
5. Do not edit a `.sql` file in a folder you do not own. The edit is refused unless you own the page.
