# The `.srsdoc` sidecar (version 2)

A sidecar is UTF-8 JSON stored beside its page, named by the page's full key plus `.srsdoc`. It is a short header
(the fields the Portal tile and the documentation page need), the list of repo workflows that feed the page, one
markdown `body` that explains the data, and a changelog. Workflow detail (schedule, steps, SQL, recent runs) is not
copied into it: the rendered page shows it live from the workflow definition.

| Page key | Sidecar key |
|---|---|
| `ai/foo/index.html` | `ai/foo/index.html.srsdoc` |
| `s3-browser/personal/jane-doe/chart.html` | `s3-browser/personal/jane-doe/chart.html.srsdoc` |
| `s3-browser/internet/zillow-monitor/index.html` | `s3-browser/internet/zillow-monitor/index.html.srsdoc` |
| `trade-ops/general/commissions/index.html` | `trade-ops/general/commissions/index.html.srsdoc`, beside the page like any other |
| `/consumer/` or `/general/` SPA route, `/general/bwg-global/` | `general/bwg_global/index.html.srsdoc`: the snake_case data folder the SPA reads, never a hyphenated `bwg-global/` folder |
| Dated-report folder, `ai/epoch_frontier/reports/*.html` | `ai/epoch_frontier/index.html.srsdoc` (the dashboard folder, never under `reports/`) |

It scopes to pages on apps.srsinvest.com: HTML pages in `srsinvest-apps`, and the dashboard routes of apps
deployed from the srs repo (`<route>/index.html.srsdoc` in `srsinvest-apps`, or the data folder for a consumer/general
SPA route, as above; `page` = `index.html`).
Workflows, skills and tools do not get one.
Read it with `s3` `download`; write it with `s3` `upload` (`if_match` when overwriting). Each segment of the key
must match `[A-Za-z0-9][A-Za-z0-9._-]*`.

## Contents
- Fields, Field guidance, Substantive change
- Working with sidecars: create, edit, update, answer, move, size, conflicts, visibility
- The body standard, Short form (Snapshot pages), Skeleton
- Validation checklist, How it renders, Migrating a version 1 sidecar, Example

## Fields

Exactly these top-level fields. The validator **rejects any other key**, so structure cannot creep back in beside
the body. The whole file must stay under 64 KiB.

| Field | Type | Required | Purpose |
|---|---|---|---|
| `srsdoc_version` | integer, `2` | yes | Schema version. |
| `page` | string | yes | File name of the sibling page, e.g. `index.html` or `chart.html`. Must equal the key's last segment minus `.srsdoc`. |
| `subtitle` | string, one line, at most 200 chars | yes | The question the page answers, or a one-line description. Shown on the Portal tile and in the header. It replaces `<meta name="description">`. |
| `owner` | email | yes | Accountable person (stored lowercased; register them in `config/people.yaml`). |
| `subsection` | string, one line, at most 40 chars, single-spaced | no | The heading the page's tile sits under on its sector page, e.g. `Real Estate`. Absent: the tile sits under "Other". |
| `dashboard_type` | one of `workflow`, `routine`, `manual`, `static`, `app` | yes | What keeps the page current. Drives the tile's Type chip and the header badge: `workflow` is Workflow, `routine` is Routine, `app` is App, `manual` and `static` are Snapshot. Nothing derives or cross-checks it, so it must be honest (below). |
| `tickers` | string[] of uppercase tickers | no | Tickers covered, e.g. `["RBLX"]`. Shown as header chips and searchable in Snowflake. |
| `workflows` | string[] (may be `[]`) | yes | Every repo workflow `name` whose steps write a file this page reads. Each matches `^[A-Za-z0-9][A-Za-z0-9_.\-]{0,79}$`; no duplicates; the order is the display order. Feeds the tile's job and Last run, the sidebar and the Snowflake links. |
| `body` | markdown string | yes, non-empty | The documentation. GitHub-README style: CommonMark, GFM tables and strikethrough, and ` ```mermaid ` fences. **No raw HTML** (shown as text) and **no images**. Links are limited to `https:` and relative URLs. |
| `changelog` | object[] | yes, at least 1 | Each `{date, by, change}`: `date` is `YYYY-MM-DD`; `by` is an email, or a system identifier for an automated author (`^[a-z][a-z0-9_.:-]{0,63}$`: `backfill`, `workflow:sync_roblox`, `claude-tag`); `change` is one line of at most 1,000 chars (keep it to a sentence or two; detail belongs in the body). Other keys in an entry are rejected. The renderer sorts newest first and shows `by` beside each date; keep it newest first in the file anyway. |

Escape the JSON properly: newlines in the body are `\n` and quotes are `\"`. Build the body as markdown first,
then JSON-encode it (for example with `json.dumps`) rather than hand-escaping.

## Field guidance

- `dashboard_type`: **`static`** = a fixed snapshot that will not change. **`manual`** = a person rebuilds it by
  re-running queries or steps (the body's "Routines and manual steps" says exactly how). **`routine`** = a
  scheduled Claude routine rebuilds or re-uploads it. **`workflow`** = a scheduled job in the srs repo writes the
  page or its data. **`app`** = an app route deployed from the srs repo that no workflow writes. A page you built by
  hand, with the JSON files you uploaded beside it, is `static` or `manual`, **never** `workflow`. A page fed by a workflow that a person
  starts by hand (the Zillow example) is still `workflow`: the job exists and its runs are tracked.
- `workflows`: list a workflow if one of its steps writes a file the page reads: the page's data file, or the page
  itself. A Live SQL page lists instead the workflow that loads a table its SQL reads (`references/live-sql.md`).
  A workflow that only feeds an upstream table does not belong here when it writes nothing the page reads;
  name it in the body's Data flow instead. Find the writers, in Claude Code, by searching `workflows/jobs/` for the
  page's folder (`grep -rn "internet/<slug>" workflows/jobs`); on claude.ai, `s3` `info` on the data file shows
  `source=workflow` and `producer=<workflow name>` tags. A Claude routine or a person is not a workflow: they go in
  the body. The tile shows the first name; the docs page shows all of them. The daily sync reports a workflow that
  writes into the page's folder but is missing from the list.
- `tickers`: uppercase, only the ones the page covers.
- `subsection`: only for a page that becomes a tile (under `s3-browser/<sector>/` or a sector root). Ask the user,
  and reuse a heading the sector page already shows when one fits. Leave it out for a personal page.
- `changelog`: a substantive change gets an entry. The first entry of a new page is "Created the page." `by` is
  the user's email; use a system identifier only for an automated author.
- Never guess. Mark anything not verified against code or data with "(unverified)" in the body.

### Substantive change (add a `changelog` entry)

Anything that alters **what a number means or where it comes from**: a data source, query, calculation or
definition; who or what moves the data (a workflow, a routine, a manual step, `dashboard_type`); scope (tickers,
metrics, periods). Styling, layout, colours, copy edits and re-runs with fresh data are not substantive and need
no entry.

## Working with sidecars

**Create.** Upload `X.html.srsdoc` in the same session as the first upload of `X.html`; never leave a new page
without one, and never skip it to save time (a Snapshot's short form takes a minute). Write the body **as you pull
data**, not at the end: for each source, its exact location, what it holds, who writes it, the query you ran and the
as-of date. If you pulled something you cannot cite, say so in the body. `workflows` lists
every repo workflow that writes a file the page reads (look them up, "Field guidance"). Start the `changelog` with today's date,
`by` = the user's email, "Created the page." Do not add `<meta name="description">` or any `<meta name="srs:...">`
tag to a new page: the page needs `<title>` only, and every other tile field comes from the sidecar.

**Edit.** Before changing `X.html`, `download` `X.html.srsdoc`, read it and keep its `etag`. If it does not exist
(`no object at '<key>'`), write one with the edit, from what the page and its data show, marking what you cannot
verify "(unverified)". If it is `srsdoc_version` 1, rewrite it as v2 in the same edit ("Migrating a version 1
sidecar").

**Update.** After a substantive change (above): update the affected body sections and `workflows`, put a new
`changelog` entry first, and upload with `if_match`. A styling, layout or copy change leaves the sidecar alone. A
pure data refresh (same sources and method, newer data) gets no entry; update the body only if it quotes an as-of
date or a state that is now stale.

**Answer.** When asked where a page's data comes from, how it is calculated, who owns it or what keeps it fresh,
`download` the sidecar and answer from its `body`, `workflows` and `dashboard_type`, quoting exact locations and
as-of dates. For a workflow's schedule, steps or last run, read the workflow YAML under `workflows/jobs/` in
Claude Code, otherwise point at the Workflows sidebar of the rendered sidecar. Say so when the body is silent,
marks something "(unverified)", or its newest changelog entry is old. With no sidecar, say the page is
undocumented and offer to write one; you may inspect the page itself, but label that as inference. If the sidecar
is missing, the nightly index (`snowflake` `query` on `SRS_MCP.CATALOG.ARTIFACTS`, filtering on `s3_key`) may
help, but the sidecar in S3 is the source of truth.

**Validate.** Run the validation checklist before every upload. Do not post the documentation link in the chat
unless the user asks; the page's gear ("Dashboard history") links to it. When they ask, it is
`https://apps.srsinvest.com/<key>.srsdoc`, taken from the `url` field the `upload` returns (the server has already
replaced `<me>` there).

**Move.** A sidecar moves with its page (SKILL.md, "Move together"). Afterwards download it, set `page` to the new
file name if it changed, fix any location in the body that names the old folder, add a changelog entry, and upload
with `if_match`.

**Size.** Keep it under 64 KiB: the validator rejects a larger one and it is the most `download` returns inline.
Trim the body (collapse a family of tables into one line, drop prose that restates a workflow) rather than cutting
locations. If `download` returns a `curl` command instead of JSON, the sidecar is already over: run the `curl`,
then trim it under 64 KiB before saving.

**Conflicts.** If an upload is refused because the etag no longer matches, download again, merge your change into
theirs and upload with the new etag. Never retry without `if_match`.

**Visibility.** Personal pages are readable firm-wide, and the nightly index copies every sidecar body into
`SRS_MCP`, which every Snowflake reader can query. Tell the user this when you write a sidecar for a personal page,
and keep out of the body credentials, client-confidential commentary, names of private sources they have not
cleared, per-person data and trade-ops desk figures.

## The body standard

The validator only checks that the body is non-empty markdown. The skill prescribes its shape so every page
answers the same questions in the same order. A Snapshot (`static` or `manual`, no workflow or routine) may use
the short form below instead. Sections, in this order (omit one only when it would be empty):

1. **`## Objective`**: one or two sentences, no more. The question the page answers and who it is for.
2. **A high-level steps diagram**, directly under the Objective with no heading of its own: one
   ` ```mermaid ` `flowchart LR` of 4 to 8 plain-language step nodes read left to right ("Vendor files" to
   "Sync to S3" to "Load to Snowflake" to "Build rollups" to "Export JSON" to "Dashboard"). Label an edge only with
   a cadence or an actor when that helps. Style nodes by who does the step (automated, manual, the page) with
   `classDef`s. It does **not** name exact tables, files or prefixes: that detail belongs to Data flow and Data
   locations.
3. **`## How it's built`**: a numbered list of 4 to 8 one-line steps in plain language. Each names who or what does
   it (a workflow by name, a routine by name, or a person) and roughly how often. A workflow gets **one clause**
   here, never its internals.
4. **`## Data flow`**: the detailed diagram, one ` ```mermaid ` `flowchart TB` with **one node per data
   location** (an external API endpoint or vendor portal, an S3 prefix, a Snowflake table or view, the page's data
   file, the page). Group nodes in `subgraph`s by system (External, S3, Snowflake, apps bucket) and style them by
   location type with `classDef`s. Label each edge with the workflow, step, routine or person that moves the data.
   Show where flows split or join. Keep it readable: at most 25 nodes; collapse a family of similar tables into
   one node (`bots.rblx.* (10 raw tables)`).
5. **`## Data locations`**: the full-detail reference, in three subsections `### Inputs`, `### Intermediates` and
   `### Outputs`. One bullet per location: the **exact location in bold** (`s3://bucket/prefix/`,
   `DB.SCHEMA.TABLE`, `https://host/path`, a portal URL), then what it holds, who writes it and what reads it next.
   Outputs say which part of the page uses each file.
6. **`## Routines and manual steps`**: only when a Claude routine or a person moves data. See the rule below.
7. **`## Good to know`**: caveats a reader needs: lags, partial periods, coverage drift, gates that make a
   "succeeded" run do nothing, known gaps.

Rules for the body:

- **Workflows are named, not restated.** Their steps, schedules, SQL and retries live in the workflow definition
  and show in the docs page's sidebar. The body names each workflow and says in one clause what it does. Never
  write a cron expression or a step list for a workflow.
- **A Claude routine or a person has no definition anywhere**, so "Routines and manual steps" is the only record
  and must be very thorough. For each: its name; where it runs; who owns it; when (schedule or trigger); what it
  does step by step; every read and write with exact locations; any filename or format rules; how to rerun or fix
  it by hand; how to check that it worked; and how to tell it failed.
- **Every location is exact and fully qualified**: the API endpoint, the `s3://bucket/prefix/`, the
  `DB.SCHEMA.TABLE`. "The vendor feed" or "a Snowflake table" is not a data source. Link external sources to
  their real URL.
- **Leave out**: PR numbers, Snowflake role or service-account names, credentials, and internal bookkeeping (Notion
  or catalog row ids).
- **Mark what you did not verify** against code or data with "(unverified)", and put the as-of date next to any
  number or state you quote ("as of 2026-10-15 the latest quarter loaded is 2026Q2").
- Mermaid: quote every node label (`A["Load to Snowflake"]`), use `<br/>` only inside those quoted labels, and
  keep `classDef` fills light with dark text so the diagram reads in light and dark mode.

### Short form (Snapshot pages)

A `static` or `manual` page with no workflow and no routine is documented in a few minutes, so it always gets a
sidecar. Its body needs only:

1. **`## Objective`**: one or two sentences.
2. **`## Data locations`** with `### Inputs` (each source exactly: the file name and where it came from, the URL,
   the MCP tool and its arguments, the `DB.SCHEMA.TABLE`; what was done to it; the as-of date) and `### Outputs`
   (each JSON file beside the page and what on the page reads it).
3. **`## Routines and manual steps`**, for a `manual` page only: the steps to rebuild it.
4. **`## Good to know`**: partial periods, gaps, "nothing refreshes this page".

The diagrams and "How it's built" are optional. Every other rule still applies: exact locations, as-of dates,
"(unverified)" for what you did not check, a changelog entry for each substantive change (a new data file or
source is one). When the page gains a workflow or a routine, rewrite the body to the full standard above.

<!-- srsdoc-short-example key=s3-browser/personal/jane-doe/exmp-traffic/index.html.srsdoc -->
```json
{
  "srsdoc_version": 2,
  "page": "index.html",
  "subtitle": "How has Example Corp's web traffic moved against its peers since 2025?",
  "owner": "jane.doe@srsfund.com",
  "dashboard_type": "static",
  "tickers": [
    "EXMP"
  ],
  "workflows": [],
  "body": "## Objective\n\nHow has Example Corp's monthly web traffic moved against its two closest peers since January 2025? A first look for the analyst covering EXMP, built from a vendor CSV.\n\n## Data locations\n\n### Inputs\n\n- **`traffic_2026-10.csv`**, attached to an email from the vendor on 2026-10-28: monthly visits by domain, January 2025 to September 2026. Loaded with pandas; rows for the three domains kept, visits summed by month.\n- **`va_company_data` `kpi_data`** (SRS MCP, Visible Alpha), company EXMP, KPI \"Revenue\", quarterly, pulled 2026-10-29: reported revenue and consensus by quarter.\n\n### Outputs\n\n- **`s3://srsinvest-apps/s3-browser/personal/jane-doe/exmp-traffic/traffic.json`**: one row per domain and month; drives the line chart and the table.\n- **`s3://srsinvest-apps/s3-browser/personal/jane-doe/exmp-traffic/va_revenue.json`**: one row per quarter; drives the revenue panel.\n\n## Good to know\n\n- September 2026 is month to date as of the file date (2026-10-28) and is labelled so on the chart.\n- Nothing refreshes this page; it is a one-off snapshot.",
  "changelog": [
    {
      "date": "2026-10-29",
      "by": "jane.doe@srsfund.com",
      "change": "Added Visible Alpha revenue and consensus as a second data file."
    },
    {
      "date": "2026-10-28",
      "by": "jane.doe@srsfund.com",
      "change": "Created the page."
    }
  ]
}
```

### Skeleton

````markdown
## Objective

Where is <company> gaining or losing <thing>, <by what split>? Built for analysts covering <TICKER>.

```mermaid
flowchart LR
  A["Vendor files"]:::manual -->|"quarterly"| B["Upload to S3"]:::manual
  B --> C["Run workflow"]:::auto
  C --> D["Load to Snowflake"]:::auto
  D --> E["Export JSON"]:::auto
  E --> F["Dashboard"]:::page
  classDef auto fill:#bae6fd,stroke:#0369a1,color:#1f2937
  classDef manual fill:#fed7aa,stroke:#c2410c,color:#1f2937
  classDef page fill:#ddd6fe,stroke:#6d28d9,color:#1f2937
```

## How it's built

1. **A person downloads the vendor report** by hand, about once a quarter.
2. Workflow `my_workflow` loads it into Snowflake and exports `data.json` beside the page.
3. The page reads `data.json` when it opens.

## Data flow

```mermaid
flowchart TB
  subgraph EXT["External"]
    SRC["https://vendor.example.com/report"]:::vendor
  end
  subgraph S3A["S3"]
    RAW["s3://bucket/vendor/raw/"]:::s3
  end
  subgraph SNOW["Snowflake"]
    TBL["DB.SCHEMA.TABLE"]:::snowflake
  end
  subgraph APPS["apps bucket srsinvest-apps/internet/my-page/"]
    JSON["data.json"]:::appfile
    PAGE["index.html"]:::page
  end
  SRC ==>|manual download| RAW
  RAW -->|my_workflow load| TBL
  TBL -->|my_workflow export| JSON
  JSON --> PAGE
  classDef vendor fill:#fde8c8,stroke:#b45f06,color:#1a1a1a
  classDef s3 fill:#d9ead3,stroke:#38761d,color:#1a1a1a
  classDef snowflake fill:#cfe2f3,stroke:#1155cc,color:#1a1a1a
  classDef appfile fill:#e1d5f0,stroke:#674ea7,color:#1a1a1a
  classDef page fill:#ffe599,stroke:#7f6000,color:#1a1a1a
```

## Data locations

### Inputs

- **[Vendor report](https://vendor.example.com/report)**: what it holds; who fetches it and how; what reads it next.

### Intermediates

- **`DB.SCHEMA.TABLE`**: what it holds, which step writes it, what reads it.

### Outputs

- **`s3://srsinvest-apps/internet/my-page/data.json`**: the one file the page needs; written by `my_workflow`.

## Routines and manual steps

Only if a routine or a person moves data. Name, where it runs, owner, when, steps, reads and writes, rerun and
fix, how to check it worked, how to tell it failed.

## Good to know

- Lags, partial periods, coverage gaps, runs that succeed but change nothing.
````

## Validation checklist (run before every upload)

The `s3` tool stores a sidecar without checking it, so a broken one fails only when someone opens it: the whole
documentation page becomes "Invalid documentation file" and lists the problems. In Claude Code with the srs repo,
`srs_core.srsdoc.parse(raw_bytes, key)` runs the same check the page uses.

1. Parses as JSON; the top level is an object with **only** the ten fields above.
2. `srsdoc_version` is `2`; `page`, `subtitle`, `owner`, `dashboard_type`, `workflows`, `body`, `changelog` all
   present.
3. `page` equals the sibling file name; `subtitle` is one line and at most 200 characters; `subsection`, if
   present, is one line, single-spaced and at most 40 characters.
4. `dashboard_type` is `workflow`, `routine`, `manual`, `static` or `app`, and tells the truth about what keeps
   the page current.
5. `workflows` is an array (`[]` is fine) of unique, valid workflow names, and lists every repo workflow that
   writes a file the page reads.
6. `body` is non-empty markdown with no raw HTML and no images; every location is exact; nothing unverified is
   stated as fact; no workflow schedule or step list is restated.
7. `changelog` has at least one entry; each has a `YYYY-MM-DD` `date`, a `by` (email or system identifier) and
   a one-line `change` of at most 1,000 characters.
8. The file is under 64 KiB.
9. No credentials, tokens or private client names anywhere (personal pages are firm-wide readable).

## How it renders

`https://apps.srsinvest.com/<sidecar key>` shows a designed documentation page, not JSON (`?raw=1` returns the
JSON). An invalid sidecar renders an error page that lists each problem with its JSON path, so a mistake is
visible, not silent. The page has:

- **Header**: the page's `<title>`, the `subtitle`, a badge for `dashboard_type`, the owner, the `subsection`, the
  sector, the ticker chips and an "Open dashboard" link.
- **Body**: the rendered markdown. Mermaid fences draw as diagrams in the browser (with the source left readable if
  the script cannot load) and follow light or dark mode.
- **Changelog**: date, author and change, newest first.
- **Footer**: last edited by, version history and the raw JSON.
- **Workflows sidebar**, open by default and collapsible, one closed section per entry in `workflows`. Closed, it
  shows the name, an Enabled or Disabled pill, the last run's status and time, the schedule in words and the next
  run. Open, it shows the workflow's description, owners, schedule (cron and timezone), the last five runs (status,
  start, duration, and the failure reason on the newest failed run) and each step with its type, compute and where
  it reads and writes (an `s3_sync` source and destination, a python step's output file). A step that runs SQL
  gets a closed "SQL" dropdown holding the full statement. It also links to the workflow's DAG view, its run
  history and its YAML on GitHub. A name that matches no workflow renders as a warning card.

On the dashboard itself, the proxy adds a gear ("Dashboard history") control at top right; its panel links to
**Documentation**, which is this page. A page with no sidecar has no such link.

On the Portal, the tile reads the header fields only: `subtitle`, `owner`, `subsection`, the Type from
`dashboard_type`, the job from the first entry of `workflows`, and Last run from the newest successful execution
across the listed workflows (otherwise the newest write in the page's own folder).

## Migrating a version 1 sidecar

Version 1 sidecars (`srsdoc_version: 1`, with a `refresh` object, `data_sources`, `lineage`, `stages` and a long
tail of prose fields) still render and still feed the tile, but they are being migrated, and a v1 file you touch
should be rewritten as v2 in the same edit:

1. `download` the sidecar and keep its `etag`. Read every field: facts in it are the starting point, not the
   truth. Check them against the page, the workflow YAML and the data before you carry them over.
2. Build the v2 header: `dashboard_type` is the old `refresh.mode`; `workflows` is the old `refresh.workflow` plus
   any other repo workflow that writes a file the page reads; keep `page`, `subtitle`, `owner`, `subsection` and
   `tickers`.
3. Write the body to the standard above. The old sources, lineage, stages, transformations, caveats, decisions and
   notes become Data flow, Data locations, Routines and manual steps and Good to know. The old `refresh.how`
   becomes the manual or routine steps. Drop old schedules, `as_of` dates and queries unless they still explain a
   number.
4. Keep the old `changelog` entries as they are (`by: "backfill"` stays valid) and add a new one: "Rewrote as
   srsdoc v2."
5. Remove every old top-level key (v2 rejects them), validate against the checklist, and `upload` with `if_match`.

## Example

A production page whose data is fed by a workflow that a person starts by hand after a manual upload: the best
illustration of a `workflow` page that also needs a thorough "Routines and manual steps" section. Note how the body
names the workflow once per step and never restates its schedule or SQL, and how the manual capture is written
out as a runbook.

<!-- srsdoc-example key=internet/zillow_loan_market_share/index.html.srsdoc -->
```json
{
  "srsdoc_version": 2,
  "page": "index.html",
  "subtitle": "Where is Zillow Home Loans gaining or losing share, county by county?",
  "owner": "chris.chang@srsfund.com",
  "subsection": "Real Estate",
  "dashboard_type": "workflow",
  "tickers": [
    "Z"
  ],
  "workflows": [
    "loan_volume_by_county_quarterly"
  ],
  "body": "## Objective\n\nWhere is Zillow Home Loans gaining or losing share of US mortgage originations, county by county and quarter by quarter (Cotality data, 2022Q1 onward)? Built for analysts covering Z.\n\n```mermaid\nflowchart LR\n  A[\"Capture Cotality reports\"]:::manual -->|\"quarterly\"| B[\"Upload to S3\"]:::manual\n  B --> C[\"Run workflow\"]:::manual\n  C --> D[\"Clean and load to Snowflake\"]:::auto\n  D --> E[\"Export JSON\"]:::auto\n  E --> F[\"Dashboard\"]:::page\n  classDef auto fill:#bae6fd,stroke:#0369a1,color:#1f2937\n  classDef manual fill:#fed7aa,stroke:#c2410c,color:#1f2937\n  classDef page fill:#ddd6fe,stroke:#6d28d9,color:#1f2937\n```\n\n## How it's built\n\n1. **An analyst downloads two Cotality reports by hand** (Zillow loans by county, and total market loans by county, both at top-counties level), about once a quarter. This is the only manual step and nothing automates it.\n2. **The analyst uploads each CSV to its own `raw/` folder in S3** under a unique filename. The folder, not the filename, tells the pipeline which report it is.\n3. **The analyst runs the workflow `loan_volume_by_county_quarterly` by hand.** It is disabled by design (no schedule), so nothing starts it automatically.\n4. **The workflow cleans the raw CSVs** into a loadable layout in a `clean/` folder, skipping files it has already cleaned.\n5. **The workflow loads the clean files into Snowflake** (append only; files already loaded are skipped) and rebuilds the market-share view.\n6. **The workflow exports the view to one compact JSON file** beside the page. (The file in S3 today was not written by this step; see Good to know.)\n7. **The page reads that JSON when it opens.** There is no other data feed.\n\n## Data flow\n\n```mermaid\nflowchart TB\n  subgraph EXT[\"External (Cotality portal)\"]\n    R7165[\"Report 7165<br/>Zillow loans by county\"]:::vendor\n    R7216[\"Report 7216<br/>Total market loans by county\"]:::vendor\n  end\n  subgraph S3A[\"S3 srs-datasets, cotality/quarterly_loan_volume_by_county/\"]\n    RAWZ[\"zillow_production_by_county/raw/\"]:::s3\n    RAWM[\"market_by_county/raw/\"]:::s3\n    CLEAN[\"clean/\"]:::s3\n  end\n  subgraph SNOW[\"Snowflake (BOTS.Z)\"]\n    STG[\"STAGE_ZILLOW_LOAN<br/>stage over clean/\"]:::snowflake\n    TZ[\"ZILLOW_PRODUCTION<br/>table\"]:::snowflake\n    TM[\"TOTAL_MARKET<br/>table\"]:::snowflake\n    VIEW[\"ZILLOW_COUNTY_MARKET_SHARE<br/>view\"]:::snowflake\n  end\n  subgraph APPS[\"apps bucket srsinvest-apps/internet/zillow_loan_market_share/\"]\n    JSON[\"zillow_loan_market_share_data.json\"]:::appfile\n    PAGE[\"index.html<br/>the dashboard\"]:::page\n  end\n\n  R7165 ==>|manual upload| RAWZ\n  R7216 ==>|manual upload| RAWM\n  RAWZ --> CLEAN\n  RAWM --> CLEAN\n  CLEAN -.-> STG\n  STG --> TZ\n  STG --> TM\n  TZ --> VIEW\n  TM --> VIEW\n  VIEW --> JSON\n  JSON --> PAGE\n\n  classDef vendor fill:#fde8c8,stroke:#b45f06,color:#1a1a1a\n  classDef s3 fill:#d9ead3,stroke:#38761d,color:#1a1a1a\n  classDef snowflake fill:#cfe2f3,stroke:#1155cc,color:#1a1a1a\n  classDef appfile fill:#e1d5f0,stroke:#674ea7,color:#1a1a1a\n  classDef page fill:#ffe599,stroke:#7f6000,color:#1a1a1a\n  linkStyle 0,1 stroke:#990000,stroke-width:3px\n```\n\nThe thick red arrows are the only manual hand-offs. Every thin arrow is a step of the workflow `loan_volume_by_county_quarterly`, started by hand after an upload.\n\n## Data locations\n\n### Inputs\n\n- **[Cotality report 7165, Zillow loans by county](https://araya.cotality.com/market-intelligence/reports/view/7165)**: Zillow's own originations by county and quarter. Needs a Cotality portal login. A person downloads it; the pipeline never calls the portal.\n- **[Cotality report 7216, total market loans by county](https://araya.cotality.com/market-intelligence/reports/view/7216)**: all lenders' originations by county and quarter (the denominator for share). Same portal, same manual download.\n- **`s3://srs-datasets/prod-datasets/cotality/quarterly_loan_volume_by_county/zillow_production_by_county/raw/`**: the raw Zillow CSVs exactly as downloaded, one file per quarter. A person writes it; the step `extract-clean` reads it.\n- **`s3://srs-datasets/prod-datasets/cotality/quarterly_loan_volume_by_county/market_by_county/raw/`**: the raw total-market CSVs, one file per quarter. A person writes it; `extract-clean` reads it. The two feeds have separate folders because Cotality gives both exports the same filename pattern (`Total Production-Top Counties YYYY.MM.DD_...csv`).\n\n### Intermediates\n\n- **`s3://srs-datasets/prod-datasets/cotality/quarterly_loan_volume_by_county/clean/`**: one cleaned CSV per raw file, named `zillow_<raw filename>` or `market_<raw filename>`. Cotality's header block is removed, the quarter is read from the file, \"Total\" rows are dropped, columns are mapped by header name, county and state are upper-cased, and an upload timestamp (the raw file's S3 modified time) is added. `extract-clean` writes it; Snowflake reads it through the stage.\n- **`BOTS.Z.STAGE_ZILLOW_LOAN`**: a Snowflake external stage pointing at the `clean/` folder above. `init-schema` creates it if missing. Its definition comes from the workflow SQL; whether the stage exists live was not checked from S3 and stays (unverified).\n- **`BOTS.Z.ZILLOW_PRODUCTION`**: Zillow county rows, one row per county per quarter per loaded file (append only, so a re-exported quarter adds rows). `load-data` writes it; the view reads it.\n- **`BOTS.Z.TOTAL_MARKET`**: the same layout for the total market, without Zillow's contribution columns. `load-data` writes it; the view reads it.\n\n### Outputs\n\n- **`BOTS.Z.ZILLOW_COUNTY_MARKET_SHARE`** (view): one row per county per quarter. For each table it keeps only the rows with the latest upload timestamp per county and quarter, joins Zillow to the market, and computes share (Zillow divided by market, empty when the market is zero) and contribution (the county's part of Zillow's total for that quarter). Rebuilt by `build-market-share` on every run; read by `export-dashboard-json`.\n- **`s3://srsinvest-apps/internet/zillow_loan_market_share/zillow_loan_market_share_data.json`**: the only file the page needs. One compact record per county and quarter with short keys (`Q` quarter, `C` county, `S` state, `ZLC`/`ZLV` Zillow count and volume, `MLC`/`MLV` market count and volume, `CS`/`VS` count and volume share, `CC`/`VC` count and volume contribution). It drives every chart and the table. Written by `export-dashboard-json`. The file there now is 1.7 MB, holds 11,271 records for 18 quarters (2022Q1 to 2026Q2) and 1,897 counties, and was last modified 2026-08-10 20:18 UTC.\n- **`s3://srsinvest-apps/internet/zillow_loan_market_share/index.html`** ([live page](https://apps.srsinvest.com/internet/zillow_loan_market_share/)): the dashboard itself. A person edits it; it only reads the JSON.\n\n## Routines and manual steps\n\nThere is no Claude routine on this page. Two things are done by a person, and there is no definition anywhere to fetch, so this section is the only runbook.\n\n### A. Capture and upload (manual, about once a quarter)\n\n- **Who:** a person with a Cotality portal login and write access to the `srs-datasets` bucket. The workflow owner is `chris.chang@srsfund.com`; who else has done the capture is not recorded (unverified).\n- **When:** about once a quarter, after Cotality has published the quarter you want. Counties report with a lag, so the newest quarter is usually incomplete; export it again later to firm it up. The exact release timing is not documented (unverified).\n- **Where it runs:** on the person's own machine and browser. Nothing runs it for them.\n- **Steps:**\n  1. Open [report 7165](https://araya.cotality.com/market-intelligence/reports/view/7165) and set the geography level to top counties. Set the time period to one quarter (for example Jan 2026 to Mar 2026). Download the CSV.\n  2. Open [report 7216](https://araya.cotality.com/market-intelligence/reports/view/7216), use the same geography level and the same one quarter, and download the CSV.\n  3. Upload the 7165 file to `s3://srs-datasets/prod-datasets/cotality/quarterly_loan_volume_by_county/zillow_production_by_county/raw/`.\n  4. Upload the 7216 file to `s3://srs-datasets/prod-datasets/cotality/quarterly_loan_volume_by_county/market_by_county/raw/`.\n  5. Repeat for each quarter you want to add or revise (the existing history was loaded as one file pair per quarter).\n- **Report settings:** only the top-counties geography level is documented in the repo. The other filters in the Cotality UI are not documented (unverified). What the cleaner needs from each file is: a six-line header block with a \"Time Period: Mon YYYY - Mon YYYY\" line as the third line and the column headers on the sixth line; `County Name` and `State Name`; and the count and volume columns it maps by header name (`Total Loans`, `Purchase`, `Refinance`, `Conventional`, `FHA`, `VA`, `Conforming`, `Nonconforming`, `Retail`, `Wholesale`, each as `count` and `volume`). The Zillow file also carries `Loan count` and `Loan volume` market-share or contribution columns.\n- **Filename rules:**\n  - Any name ending in `.csv` works. The cleaner ignores other file types. Keeping Cotality's timestamped name is fine.\n  - The name **must be new** for every upload. The cleaner skips a raw file whose cleaned copy already exists, so re-uploading under an old name changes nothing.\n  - Do not put `zillow_` in a market file name, and do not put `market_` in a Zillow file name: the load step picks files by those words in the cleaned name, so a stray word can load a file into both tables or the wrong one.\n  - The quarter comes from the \"Time Period\" line inside the file, not the name. Export one quarter per file: the cleaner labels every row with the quarter the range ends in.\n- **How to tell it went wrong:** nothing reports a missing or mis-filed upload. The workflow simply loads zero new rows. Check the result as in section C.\n\n### B. Run the workflow (manual, right after each upload)\n\n- **Why manual:** `loan_volume_by_county_quarterly` has no schedule and is disabled by design, because new input only appears a few times a year. The sidebar shows it as Disabled; that is expected.\n- **How to run it:** from a checkout of the `srs` repo with AWS credentials for the SRS account, run this from the repo root:\n\n  `python scripts/run_workflow.py loan_volume_by_county_quarterly`\n\n  It starts one execution of the deployed workflow and prints an execution ARN and a console link. Add `--status` to list executions, or `--stop` to stop the latest running one. The run takes the five steps in order: `extract-clean`, `init-schema`, `load-data`, `build-market-share`, `export-dashboard-json`. To rerun a single step, add `--step <name> --mode remote`. The Workflows UI has a run endpoint that starts any workflow by name; whether its button offers a disabled workflow is not verified (unverified).\n- **Safe to rerun:** yes. Cleaning skips files already cleaned, loading skips files already loaded, and the view and the JSON are rebuilt from scratch.\n- **How to tell it failed:** a failed run posts to the Slack alert channel `C0AM23MFBFZ` and shows as failed in the sidebar's run history (or `/workflows/runs/loan_volume_by_county_quarterly/`). As of 2026-10-15 no executions are recorded for this workflow at all, so the run history may be empty or incomplete (unverified).\n\n### C. Check that it worked\n\n1. In Snowflake, run `SELECT MAX(TIME_PERIOD), MAX(ZG_UPLOAD_TIMESTAMP), COUNT(*) FROM BOTS.Z.ZILLOW_COUNTY_MARKET_SHARE;`. The maximum `TIME_PERIOD` (a value like `2026Q3`) should be the quarter you just uploaded, and the upload timestamp should be today's upload. As of 2026-10-15 it was `2026Q2`, 11,271 rows, last upload 2026-08-06.\n2. Check the `LastModified` of `s3://srsinvest-apps/internet/zillow_loan_market_share/zillow_loan_market_share_data.json` (for example with `aws s3api head-object --bucket srsinvest-apps --key internet/zillow_loan_market_share/zillow_loan_market_share_data.json`). It should be from the run you just did. As of 2026-10-15 it is 2026-08-10 20:18:47 UTC.\n3. Open the [dashboard](https://apps.srsinvest.com/internet/zillow_loan_market_share/) and confirm the new quarter appears in the Quarter dropdown and in the table.\n\n## Good to know\n\n- **Reading the page.** Share versus contribution by county; bubble size is the year-over-year share change (green gaining, red losing). Pick counties, a state, or the top 10 or 20 markets to see their combined quarterly share and contribution in a line chart and a sortable table.\n- **Stale between refreshes is normal.** The page only moves when a person uploads and runs the workflow. As of 2026-10-15 the latest quarter loaded is 2026Q2 (files downloaded 2026-08-05); 2026Q3 has not been loaded. The page's subtitle reads its date range from the data, so it shows 2022 Q1 - 2026 Q2.\n- **The newest quarter can be incomplete.** Counties report on a lag. A quarter exported again later arrives as a new file; the view keeps the latest upload per county and quarter, so the newer numbers win and the older rows stay in the tables.\n- **A \"succeeded\" run can do nothing.** If the upload reused an old file name, or landed in the wrong folder, every step still succeeds and the page does not change. Always check section C.\n- **Zillow versus market is decided by the S3 folder**, because Cotality names both exports the same way.\n- **Do not re-save old clean files.** Snowflake forgets which files it loaded after about 64 days; touching an old file in `clean/` would load it a second time and duplicate rows. The cleaner is built to avoid this.\n- **Empty shares become 0 in the JSON.** The view leaves share empty where the market total is zero or missing, but the export writes 0 for any empty value, and the page would show a 0 as 0.00%. The current file has no empty or zero value in any field, so no county shows this today.\n- **The JSON in S3 was put there by hand, not by the workflow.** It has no workflow or producer tag, is dated 2026-08-10, and is byte-identical to the file beside the analyst's v2 page, which `chris.chang@srsfund.com` uploaded from a command line on 2026-08-06. It has the layout, ordering and row count (11,271) that `export-dashboard-json` produces, and no run of the workflow is recorded. A real run will overwrite it with a tagged file.\n- **The table is a roll-up, not county detail.** Each row is one quarter for the current selection (all states, one state, top 10 or 20, or the counties you picked), summed across the selection. Its Rank column always shows a dash. County-level rank, share and contribution show only in the bubble tooltips and the county search list. Rank counts only counties with at least 10 Zillow loans and $1M of volume.\n- **Not the same as the Zillow listings feed.** The workflow `sync_zillow` loads unrelated Zillow listings data and does not feed this page.",
  "changelog": [
    {
      "date": "2026-10-16",
      "by": "oscar.crowley@srsfund.com",
      "change": "Objective section and high-level steps diagram added."
    },
    {
      "date": "2026-10-15",
      "by": "oscar.crowley@srsfund.com",
      "change": "Rewrote as srsdoc v2: body replaces the structured fields; documents the manual capture in full; page behaviour and data file checked against S3."
    },
    {
      "date": "2026-10-09",
      "by": "backfill",
      "change": "Migrated from SRS_MCP.CATALOG"
    },
    {
      "date": "2026-10-12",
      "by": "backfill",
      "change": "Added subsection; removed refresh.cadence (the schedule comes from the workflow)"
    }
  ]
}
```
