---
name: apps-dashboarding
description: Builds, edits, publishes and documents dashboards, charts and HTML pages on apps.srsinvest.com (the srsinvest-apps S3 bucket), from a one-off chart to a page a workflow refreshes, each with a `.srsdoc` documentation sidecar (data flow and changelog). At SRS this is the default destination for any dashboard, chart or page of data, including one built from a CSV or a file from the chat, email, SharePoint or online, unless the user names another destination (a Claude artifact, Tableau, Notion, a file). Use when the user wants to create, edit, restyle, refresh, preview or publish a dashboard, chart or HTML page, wants one refreshed on a schedule, shares an apps.srsinvest.com or s3://srsinvest-apps link, or asks where a page's data comes from, who owns it or what keeps it fresh. Also use when the user wants part of a page emailed by Dashboard Subscriptions (making a section snippable, hiding controls from the email, or making a view filterable by URL).
user-invocable: true
argument-hint: "[page key or apps.srsinvest.com URL]"
---

You are working with **bobby-ashkenazi**, a **analyst** user, assigned sectors: **ai, software**. Follow that
role's row throughout:

| Role | Builds | Reads (`s3` tool) | Writes | Default home for a new page |
|---|---|---|---|---|
| **data-team** | every Type; Workflow and App through a PR | the whole bucket except `trade-ops/` | the whole bucket except `trade-ops/`; deletes only inside `s3-browser/` | `s3-browser/personal/<me>/<slug>/` while it is being built; `s3-browser/<sector>/<slug>/` once the user says it is ready ("Where data-team pages go") |
| **analyst**, **analyst-test** | Snapshot and Routine; Workflow or App is a Promotion request | all of `s3-browser/` and the nine sector roots (`ai/`, `internet/`, ...); never `trade-ops/` | `s3-browser/personal/<me>/` and each `s3-browser/<sector>/` they are assigned | `s3-browser/personal/<me>/<slug>/` to test, then their sector folder ("Personal first, then the sector") |
| **trade-ops** | Snapshot and Routine; Workflow or App is a Promotion request | all of `s3-browser/` and `trade-ops/` (sector roots open in the browser, not through the `s3` tool) | `s3-browser/personal/<me>/` and `trade-ops/` | desk data: `trade-ops/general/<slug>/`; anything else: `s3-browser/personal/<me>/<slug>/` ("Trade-ops data stays in trade-ops/") |

Roles not in the table:
- **admin** follows the **data-team** row, and can also read and write `trade-ops/`.
- **compliance, ir, finance, office-manager** write like an analyst with no sector (their personal folder only),
  but read less: all of `s3-browser/`, not the nine sector roots. Compliance, ir and finance also read
  `trade-ops/`. When a key they ask about is refused, say they have no access to it rather than retrying.

`s3` `my_access` is the live answer for every role.

**Every new page starts in the personal folder, whatever the role** (except trade-ops desk data, and Workflow or
App pages, which a repo job or deploy writes). Move it to a sector folder only when the user says it is ready to
share, or asks for that location by name.

The assigned sectors were fixed when the plugin was built; `s3` `my_access` is the live answer. Run it before
offering a location, and where the two disagree, `my_access` wins. Everyone reads every sector folder and every
personal folder under `s3-browser/`; each person edits only their own personal folder and their assigned sector
folders. `trade-ops/` is read by trade-ops, admin, compliance, ir and finance (not data-team) and written only by
trade-ops and admin.

# Apps dashboarding

Every dashboard is an HTML page in `srsinvest-apps`, its data in JSON files beside it, and a documentation
sidecar `<page>.html.srsdoc` (`ai/foo/index.html.srsdoc`) that feeds the Portal tile and renders as a
documentation page.

References (one level deep; read the one a step names before doing that step):
- `references/srsdoc.md`: the sidecar: fields, body standard, create/edit/update/answer rules, validation checklist.
  **Read it before writing or editing any sidecar.**
- `references/publishing.md`: where pages go, size limits, preview, overwriting safely.
- `references/dashboard-patterns.md`: interaction and theming patterns and the pre-preview checklist.
- `references/themes/README.md`: the themes and which to recommend.
- `references/page-template.html` (SRS Default) and `references/themes/srs-finance.html` (SRS Finance): the pages
  to start from.
- `references/workflow.md`: Workflow pages (Claude Code only).

## Links: every S3 key is a website URL

`s3://srsinvest-apps/<key>` (or `key` in the `s3` tool) is `https://apps.srsinvest.com/<key>`. Whenever you create,
move or edit a page, end with its link and, for a tile, the hub it appears on. Do not link the sidecar's
documentation page in the chat unless the user asks for it.

| Key | Page URL | Also shown |
|---|---|---|
| `s3-browser/personal/<me>/<slug>/index.html` | `https://apps.srsinvest.com/s3-browser/personal/<me>/<slug>/index.html` | the S3 Browser at `.../s3-browser/personal/<me>/`; never a tile |
| `s3-browser/<sector>/<slug>/index.html` | `https://apps.srsinvest.com/s3-browser/<sector>/<slug>/index.html` | a tile on `https://apps.srsinvest.com/<sector>/` (the hub can lag about a minute) |
| `<sector>/<slug>/index.html` (workflow pages) | `https://apps.srsinvest.com/<sector>/<slug>/` | a tile on `https://apps.srsinvest.com/<sector>/` |
| `trade-ops/general/<slug>/index.html` | `https://apps.srsinvest.com/trade-ops/general/<slug>/` | a tile on `https://apps.srsinvest.com/trade-ops/general/` (desk only) |

- Under `s3-browser/` the page's own URL ends in `index.html`: the folder URL opens the S3 Browser's file list.
  Everywhere else give the folder URL, ending in `/`, never `.../index.html`.
- The sidecar is the page URL's key plus `.srsdoc` (`.../<slug>/index.html.srsdoc`); it renders as a page, not JSON.
- `<me>` is a placeholder the tool resolves; never show it in a link. Use the `url` fields the `s3` tool returns;
  `page_url` (from `upload_large` with `files`, and a folder `copy`/`move`) is already the right link.
- A pasted URL maps back the same way: a folder URL ending in `/` is `<key>index.html`.

## Two runtimes

- **claude.ai** (MCP tools, plus a code-execution sandbox that can run the `s3` tool's `curl` commands; no repo):
  Snapshot and Routine dashboards end to end. Workflow and App dashboards: prepare and request them ("Promotion").
- **Claude Code** (the srs repo and a shell): every Type. Workflow pages follow `references/workflow.md` and the
  PR flow; preview with `scripts/local_dev/html_preview/`.

## Pick the Type first

The Type is what keeps the data current, not who saved the HTML. Decide it before the location; it becomes the
sidecar's `dashboard_type`.

| Type | `dashboard_type` | Kept current by | Who may build it |
|---|---|---|---|
| Snapshot | `static` / `manual` | nothing, or a person re-running the queries | anyone |
| Routine | `routine` | a scheduled Claude routine | anyone |
| Workflow | `workflow` | a scheduled job in the srs repo | a data-team Workflow owner, via PR |
| App | `app` | repo code deployed on merge | data team, via PR |

Offer only what the caller can build (the role table), and only locations `my_access` lists as writable. Never
record the role in the sidecar.

## Where data-team pages go

While being built, a data-team page lives in `s3-browser/personal/<me>/<slug>/` like anyone's. When ready, the
default is `s3-browser/<sector>/<slug>/`, which the sector's analysts can also edit; that includes a Workflow page,
where the job writes only `data.json`. Use the sector root `<sector>/<slug>/` only when the user asks for it, the
sector is `general` (not assignable, so no `s3-browser/general/`), or a job builds what is rendered and there is no
hand-editable page. Details, including the `s3:GetObject` grant a job needs to publish into `s3-browser/`:
`references/publishing.md` ("Where a page goes") and `references/workflow.md` ("Where the page lives"). Never move
a live page between a sector root and `s3-browser/` unless the user asks: its URL is shared.

## Personal first, then the sector

A new page is built at `s3-browser/personal/<me>/<slug>/` (page, data files and sidecar together), and that folder
is its preview. `s3-browser/personal/<me>/drafts/<slug>/` is only for previewing an edit to a page that lives
elsewhere. A personal page is never a tile but is readable firm-wide.

When the user says it is ready for the sector team and `my_access` lists `s3-browser/<sector>/`:
1. Ask for the `subsection` heading (the tile's category; reuse one the hub already shows when it fits) and agree
   the slug. `list_objects` `s3-browser/<sector>/<slug>/`: if anything is there, the slug is taken (a folder move
   overwrites without asking), so pick another.
2. One folder `move`: `key` = `s3-browser/personal/<me>/<slug>/`, `dest_key` = `s3-browser/<sector>/<slug>/` (both
   ending in `/`). If it reports anything under `failed`, or an object with `source_deleted: false`, sort those out
   one by one before going on.
3. Update the sidecar: add `subsection`, add the changelog entry "Published to the <sector> sector", fix any
   location in the body that names the old folder, upload with `if_match`.
4. `list_objects` the personal folder to confirm it is empty, and `check` the new page.
5. Give the user the move's `page_url` and the sector hub, and ask them to check the tile (one reload may be
   needed).

If the user does not hold the sector, a teammate in it or a data-team member publishes it for them; the user stays
the Owner.

## Trade-ops data stays in trade-ops/

`trade-ops/` is read by trade-ops, admin, compliance, ir and finance, never by analysts or data-team; every analyst can read all of `s3-browser/`, personal folders
included. So for a trade-ops user:
- **Desk data** (commissions, broker payments, reconciliations, positions, P&L, counterparty or client detail) is
  built, previewed and published at `trade-ops/general/<slug>/index.html`, drafts included. Every page there is a
  desk-only tile (a page elsewhere under `trade-ops/` is never one), so give a draft a plainly marked `<title>` ("Draft: ...") and subtitle, and delete or retitle it
  when it ships. Ask for a `subsection` as for any tile (default `General`). The sidecar body describes sources and
  data flow, never desk figures, client or counterparty names.
- **Anything else** (a market chart, a test of the template, public or research data) may go in
  `s3-browser/personal/<me>/`.
- If you cannot tell which it is, ask before the first upload: a desk page in a personal folder is readable
  firm-wide immediately.

## Build flow (new dashboard)

Copy this checklist and tick it off:

```
- [ ] 1. Route: Type and slug agreed
- [ ] 2. Data: Snowflake data as `sql/<name>.sql` files (Live SQL), anything else in its own JSON file; location and as-of date noted
- [ ] 3. Page: theme agreed, built from its template, dashboard-patterns checklist run
- [ ] 4. Publish: data, page and sidecar uploaded to the personal folder (trade-ops desk data: trade-ops/general/); check passes; links given
- [ ] 5. Iterate, then publish to the sector when the user says it is ready
```

1. **Route.** Pick the Type and the slug yourself and state them; change them if the user objects. The location is `s3-browser/personal/<me>/<slug>/` unless the user names
   another or it is trade-ops desk data; do not ask where it should go. The slug is lowercase kebab-case
   (`loan-market-share`), unique within its parent folder; the page is `<slug>/index.html`.
2. **Data.** Pull the data into files and shape it with code, not by hand. As each source arrives, note its exact
   location (the URL, the email and attachment name, the `s3://` prefix, the `DB.SCHEMA.TABLE`, the MCP tool and
   its arguments), the query and the as-of date: the sidecar body is written from these notes.
   - **Where the data lands.** Claude Code: the scratchpad. claude.ai: the code-execution sandbox. A file attached
     in the chat is already a file there; a public URL is fetched there with Python; an `s3://srsinvest-apps` file
     is read with `download` `to_file=true`.
   - **Email and SharePoint files (Microsoft 365 connector)** arrive as text in the conversation, not as files. An
     email attachment comes back whole only up to about 200,000 characters (about 200 KB of CSV); beyond that it is
     cut off with no way to page on, and over 5 MB it is refused. Check its last row is complete and its dates reach
     the end you expect; if it was cut, say so and ask for the file in SharePoint or OneDrive, attached in the
     chat, or by its public URL. A SharePoint or OneDrive file is read page by page: read only the pages you need,
     and split a long file across parallel agents. Write what you read to a file with code before transforming it.
   - **Data in Snowflake: Live SQL is the default, and preferred.** Whenever the data the page shows is in
     Snowflake, put one `sql/<name>.sql` file per query beside the page and load it with the Live SQL loader. The
     rows never pass through the conversation, and no one has to run a job. A table a repo workflow loads is read
     the same way. A publish job that writes JSON is still right in a few cases (`references/live-sql.md` lists
     them). Read `references/live-sql.md` before you build it.
     - **Big data: filter in the query.** When the data is too big to load whole (thousands of tickers, years of
       daily rows), give the `.sql` file a `-- @param` so the query returns only the slice asked for. The page's
       address sets it (`?ticker=RBLX`), and the page can change it without a reload. Each value has its own cached
       rows.
     - **Refreshing:** opening or reloading the page runs every query again (at most once every 15 s) and redraws
       when the new rows arrive. The header's **Refresh** button does the same.
   - **Data not in Snowflake goes in JSON files.** Rows from any other MCP tool (`va_company_data` through the
     `va-financials` skill, any other), a file from the chat, email or SharePoint, or a web source: aggregate first
     (hundreds of rows, not tens of thousands), then write them to their own JSON file with code.
   - **Join on codes and IDs, never display names.** When matching rows across or within sources, use the code or
     ID column (area code, ticker, CIK, company ID). Where a source has no ID (Revelio, a vendor CSV), resolve the
     exact name first and confirm it. Names repeat across levels ("West Midlands" is both a region
     and a county) and across entities ("Compass" the brokerage and "Compass Group" the caterer).
   - **Workflow page: route each source** (`references/workflow.md`, "Route each source"). On claude.ai, the
     Promotion request names each `s3://` source. A Snapshot can read files directly.
   - **Never cut off recent data.** Keep the partial current period in every number, label it ("week to date", a
     marked last point), and apply the same cutoff to the KPIs, table and chart, in the query.
   - **No per-person data on a page others can read.** Aggregate user-level rows (emails, names) away before the
     data reaches the page; counts are fine.
3. **Page.** Agree the theme ("Dashboard behaviour"), start from its template, follow its fill-in comment and keep
   its built-ins. Run the `references/dashboard-patterns.md` checklist before you preview.
   **Tabular data never goes inline in the HTML**: each table or series is a JSON file in the page's folder, listed in the template's
   `DATA_FILES`, shaped `{"generated_at": "<ISO UTC>", "<block>": [rows]}` (never a bare array; wrap pandas
   `to_json(orient="records")`), each block name in one file only. **Write strict JSON**: a missing value is
   `null`, never `NaN` or `Infinity` (the browser rejects the whole file and the page shows an error banner
   instead of data). Build rows with `json.loads(df.to_json(orient="records"))`, which writes `null`; never
   `df.to_dict()` straight into `json.dumps`. Always pass `allow_nan=False` to `json.dump`/`json.dumps`, and
   before uploading read each file back with `json.loads(text, parse_constant=<a function that raises>)` (plain
   `json.loads` accepts `NaN`). Size limits: `references/publishing.md`.
4. **Publish to the personal folder** (trade-ops desk data: `trade-ops/general/<slug>/`). Upload each data file,
   then the page, then the sidecar. Files on disk go up
   together with one `upload_large` call with `files` (key, `size_bytes`, `sha256` each): run the script it returns,
   as given, from the folder holding them. Write the sidecar in this same turn ("The sidecar"). Run `check` on the
   page and fix every `error`; `check` reads only the HTML, so it does not prove the data files load. Give the user the page URL. Never use an Artifact as the test
   page, and in this skill's flow never call the Artifact tool or load `artifact-design` (a Claude artifact is
   built only when the user names one as the destination).
5. **Iterate, then share.** Edits while the page is personal follow "Edit a page" without the draft step. When the
   user says it is ready, follow "Personal first, then the sector". Workflow: merge, run the publish step once,
   then enable the job (`references/workflow.md`).

## Dashboard behaviour

Every dashboard has these; `references/dashboard-patterns.md` has the code.

- **Time series get a rolling average** (7 days for daily data; pick the window from the data's frequency and
  noise). Raw series faint, rolling line solid, window in the label ("7-day avg").
- **Tables sort** on header click. **Legends filter** on click. Every chart has **hover tooltips** and a
  **full-screen** button.
- **A page-wide filter lives in the URL** as a real query parameter (`?quarter=2026Q2`), read on load and written
  with `history.replaceState`. Never `#` routing.
- **A view someone will want emailed must be reachable by URL.** Dashboard Subscriptions loads the page in a fresh
  browser with only the URL query, so a view chosen by a control kept in `localStorage` or only in memory can only
  ever be emailed at its default. When a tab, metric, period or region choice (page-wide or inside one card) is
  something a subscriber would want in an email, put it in a query parameter (pattern 6); other controls may stay
  as they are. To test: click it, open the URL in a private window; if the view is not the same, a subscription
  cannot capture it.
- **Every card and chart carries a `data-srs-section` marker**, which Dashboard Subscriptions uses to email it.
  **Never rename or remove an existing marker** in an edit; a subscription may depend on it (pattern 9).
  Without markers nothing breaks, but the page can only be emailed whole; when someone asks to subscribe to
  part of a page that has none, add them (on an existing page too).
- **Pick the theme with the user** from `references/themes/README.md`; there is no unthemed option. When the
  request names none, recommend **SRS Finance** for trade-ops, fund or finance pages and **SRS Default** otherwise.
  The page links its theme's versioned files (`/~srs/themes/<theme>/v<N>/theme.css` and `theme.js`). Check both
  modes.
- **Light / Dark belongs to the site.** The frame's top-bar icon sets it and `theme.js` follows. Style both modes
  through `data-theme`, redraw charts on `srs:themechange`; never add a page-level switch, set `color-scheme` or
  read the `srs_theme` parameter.
- **Owner colour changes** override tokens in the page's own `<style>` after the theme link, never a theme version.
  Run the `dataviz` skill's `validate_palette.js` on any colour you add and tell the owner the result.
- **Agents can read it.** SRS MCP's `page` tool browses a page by its headings, controls and legends: every chart
  and table card opens with a heading, controls are native and labelled, headline figures are in text, and the
  same data and URL render the same page.

## The sidecar

Every page has one, written in the same session as the page's first upload. The essentials:
- **`owner`**: the accountable person's email (the user, unless they say otherwise).
- **`subtitle`**: the page's one-line description, the question it answers (at most 200 characters).
- **`subsection`**: the category heading its tile sits under on the hub (at most 40 characters). Ask the user for
  it when the page becomes a tile; leave it out for a personal page.

Fill the rest (a truthful `dashboard_type`, `workflows`, the `body`, the `changelog`) to `references/srsdoc.md`,
which also says when an edit needs a changelog entry, how to answer "where does this data come from", and the
checklist to run before every upload. Never invent a source, an as-of date or a workflow name: mark it
"(unverified)".

## Safety rules

- **Versioning is the undo.** `srsinvest-apps` is versioned: every overwrite or delete keeps the previous version
  for 180 days. Anyone can see a page as it was on a past date from the gear ("Dashboard history") at the top right
  of the page. Tell the user this when they worry about breaking a page. Only if they ask to put an old version
  back: `references/publishing.md`, "Going back to an earlier version".
- **Read before you overwrite.** `download` or `info` the object, keep its `etag`, and upload with `if_match`. If
  refused, download again, merge, retry; never retry without `if_match`.
- **Never hand-edit an object a job or deploy writes**: `s3` `info` shows `source=workflow` or `source=deploy`.
  Change the job or the repo instead.
- **Move together.** To move or rename a page, `move` its data files, then the page, then its sidecar (or the whole
  folder: `key` and `dest_key` ending in `/`), then update the sidecar (`references/srsdoc.md`, "Move"). Never leave
  a sidecar or data file behind.

## Edit a page

Resolve the page key from the URL first ("Links"). App routes and SPA routes keep their sidecar elsewhere:
`references/srsdoc.md` (the key table at the top).

1. `s3` `my_access`: if no write prefix covers the key, say so and stop (offer a copy in their own folder). Download
   the sidecar and read it; `info` the page and stop if a job or deploy writes it.
2. Download the page and note its `etag`. Edit a small page inline and save with `upload`; one over about 20 KiB
   is downloaded with `to_file=true`, edited with code and saved with `upload_large`. A data change edits the JSON
   file, not the page; a new source is a new JSON file in `DATA_FILES`. A page with inline rows moves them out in
   the same edit.
3. Preview. A page in the caller's own personal folder is saved in place. Any other page: upload the edited page
   and a copy of every data file it reads to `s3-browser/personal/<me>/drafts/<slug>/` and let the user check it.
   A `trade-ops/` page is edited in place (no draft outside the desk folder; versioning keeps the old copy). A
   one-line copy fix may skip the draft if the user says so.
4. Upload new or changed data files first (with `if_match` when they already exist: a page whose `DATA_FILES`
   names a missing file fails to load), then the approved page bytes to the page key with `if_match` (never
   `copy` the draft over a live page: `copy`'s `if_match` checks the draft).
5. Update the sidecar if the change was substantive (`references/srsdoc.md`). Give the user the page URL; delete the
   draft.

## Routine and Workflow pages

- **Routine.** Pass `routine` (a short lowercase name) on every `s3` upload; publish with `upload`, never by copying
  a draft. From a shell, `aws s3api put-object ... --tagging "routine=<name>&uploaded_by=<owner>&source=cli"`, never
  `aws s3 cp` (untagged objects could be deleted). The sidecar body documents the routine in full.
- **Workflow.** The job writes `data.json` (or, for a reviewed page, `index.html` too) and never the sidecar. Set
  `dashboard_type` to `workflow` and list the job in `workflows`. Building the job: `references/workflow.md`.

## Promotion to a Workflow dashboard

When the owner wants a Snapshot or Routine page refreshed by a job and cannot build the job themselves:
1. Add "Requested: promote to a Workflow dashboard, <schedule>, <date>" to the body's `## Good to know`, and a
   changelog entry.
2. Post in Slack `#dashboard-standardization` (draft it if no Slack tool is available): the page URL, the sidecar
   URL, the queries, the schedule wanted, the owner, and each `s3://` source not yet in Snowflake. The data-team
   member who builds the job becomes its Workflow owner; the analyst stays the Owner. When it ships, set
   `dashboard_type` to `workflow`, add the job to `workflows` and remove the request line. The page does not move.

## Dashboard Subscriptions

Only when the user asks about subscriptions or emailing part of a page. Dashboard Subscriptions
(`https://apps.srsinvest.com/dashboard-subscriptions/`, Data Team and Admin today) emails images of chosen page
sections on a schedule, rendered in a fresh browser from the page's default view plus a URL query. What a page
needs, edited as in "Edit a page" (code: `references/dashboard-patterns.md` patterns 9 and 6):
- **Snippable**: `data-srs-section="<id>"` on the element that already wraps the card or box (short kebab-case id
  naming the content). Unmarked parts can only be emailed as the whole page.
- **Hidden in the email**: `data-srs-hide` on controls inside a section (pickers, toggles, full-screen buttons).
- **Filterable**: a view the subscriber wants emailed (a tab, metric, period, region) is a URL query parameter,
  never `localStorage` or memory, or only its default can be emailed. Test: click it, open the URL in a private
  window, and the same view must open.
- **Never rename or remove a marker** once published: a subscription using it emails that section as missing (the
  email still goes, the footer names it, the subscription shows `partial`).

Then the subscriber adds it in the app's live picker (sections show by their first heading, else the id), and
**Send to me** sends a real test email. Note a new marker in the sidecar changelog.

## Never

- Inline tabular data in the HTML.
- Put "[Live SQL]" in a page's title. The loader's pill marks the page (`references/live-sql.md`).
- Start a new page outside `s3-browser/personal/<me>/` unless the user asked for that location (trade-ops desk data
  and Workflow or App pages excepted).
- Upload a page without its sidecar, or overwrite anything you have read without `if_match`.
- Set `dashboard_type` to `workflow` for a page you built by hand.
- Hand-edit an object a job or deploy writes.
- Delete a sidecar to "fix" a validation error: fix the JSON.
