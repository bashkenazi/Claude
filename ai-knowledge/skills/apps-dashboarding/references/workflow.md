# Workflow dashboards (Claude Code, the srs repo)

A Workflow dashboard is kept current by a scheduled job in `workflows/jobs/<category>/`. Only a data-team member
can ship one (it needs a PR). The analyst who asked stays the **Owner**
(sidecar `owner`, accountable for what the numbers mean); the data-team member is the **Workflow owner** (the job
YAML's `owners:`, accountable for the job running). Promotion adds a Workflow owner; it never replaces the Owner.

Read `workflows/CLAUDE.md` and `workflows/WORKFLOW_SPEC.md` first.

This file builds the **publish** job. Ingest (loading files into Snowflake) belongs to the `build-workflow` skill.

**Data in Snowflake: prefer a Live SQL page to a publish job.** When the page's data is in a Snowflake table, or
the ingest job you are building loads it into one, the page queries the table with Live SQL
(`references/live-sql.md`): no publish step and no `data.json`. Its sidecar lists the job that loads the table in
`workflows`. A publish job that writes JSON is for data that is not in Snowflake, and for the cases
`references/live-sql.md` lists: processing a query cannot do, a subscribed page whose emails must carry each load,
or a user who asks for a scheduled publish job.

## Route each source

For each source the page reads, find its loader: `grep -rln "<TABLE>" workflows/jobs` for a table, the
`srs-vendors` or sync-service prefix for a file. Then:

```
s3:// files, no Snowflake table yet
 ├─ vendor drop                → invoke build-workflow `mapping` without asking, return once its PR is open
 └─ sync-service S3-only feed  → invoke build-workflow `mapping` on the feed's destination prefix (sync-service
                                 keeps copying the files), return once its PR is open
Snowflake table                → a Live SQL page reads it (above); the branches below for the cases it lists
 ├─ loaded by a repo workflow  → publish step at the end of that job, or a `<name>_dashboard` job it starts
 └─ loaded by sync-service     → scheduled `<name>_dashboard` job reads it as is (no migrate)
```

After build-workflow, the new ingest job is the "repo workflow" case, but it exists only on the ingest PR's
branch: commit the publish step to that branch so ingest and publish ship in one PR. The job lands
`enabled: false`, so the page first refreshes after the enable PR. Chained example:
`sonar/sonar_hts_dashboard.yaml`, started by `sonar/sonar.yaml`. Migrate a sync-service-loaded table only when the
page must refresh right after each load rather than on a schedule. List every job that writes a file the page
reads in the sidecar's `workflows`, and name the ingest job in the body's Data flow.

## Where the page lives

`s3-browser/<sector>/<slug>/` by default, so the sector's analysts can edit the page and its sidecar while the job
keeps `data.json` fresh (`sonar/sonar_hts_dashboard.yaml` publishes this way). `general` is not an assignable
sector, so a General page always goes under `general/`. Use the sector root `<sector>/<slug>/` otherwise only when
the user asks for it or there is no hand-editable page: heavy Python preprocessing builds the page from a reviewed
repo template, or a spec a repo app renders (e.g. `/general/cleveland-research/`, whose job writes
`general/cleveland_research/spec.json` for the General SPA). Below, `<folder>` is whichever you chose.

**The job must be able to read `<folder>`.** `publish()` reads the live `data.json` before every rewrite, so a role
that can write but not read the folder succeeds on the first run and fails on every later one. The Fargate task
role can write every `s3-browser/<sector>/` (PutObject only) and reads only some prefixes (`grep -n s3:GetObject
infra/stacks/scheduler_stack.py`; today `ai/*`, `general/*`, `consumer/*` and a few leaves, not `internet/*` or
`mobility/*`). If `<folder>` is not covered, add a folder-scoped `s3:GetObject` grant on `<folder>*` in the same PR,
as SONAR's `s3-browser/apac/sonar/*` grant does, and test with a second remote run, not just the first.

## Who writes which file

```
<folder>/data.json            the job, every run (publish())
<folder>/index.html           the Owner, in the bucket with the s3 tool (default)
                              or the job, from a repo-committed template (opt-in, reviewed pages)
<folder>/index.html.srsdoc    the Owner, in the bucket; the job never touches it
```

The page fetches `data.json` from its own folder (the proxy's CSP allows its folder and below). Start the page from
`references/page-template.html` with `DATA_MODE = "file"`. The page needs no stale setting: list the job in the
sidecar's `workflows` and its tile shows on time or delayed, from the job's schedule and its last
successful run. Opt in to a repo-committed `index.html` only when the page
needs review (trade-ops style); then it lives under the job's `artifacts/` and nobody edits it in the bucket.

## The publish step

The last step calls the shared publisher, never `put_object` directly:

```python
import json, sys
from srs_core.snowflake_exec import execute_sql
from workflows.jobs._shared.dashboard_publish import clean_rows, publish

event = json.loads(sys.stdin.read() or "{}")   # a python step's input arrives on stdin (WORKFLOW_SPEC.md)
rows = clean_rows(execute_sql(QUERY, warehouse="light")["rows"])
publish(
    prefix="s3-browser/ai/<slug>/",              # or "ai/<slug>/" (see "Where the page lives")
    data={"rows": rows},
    min_rows={"rows": 2},                       # default 1 per list block; 0 is refused
    page=None,                                  # or the repo template's text, for an opt-in reviewed page
    dry_run=event.get("dry_run", False), out_dir=event.get("out_dir"),
)
```

Every check runs before any write (data first, then an opt-in page) and fails the step, so the last good data stays on the page and `on_failure`
fires: `min_rows` (empty or partial loads), optional `anchors` (one row's value within a tolerance %), size (warn over
2 MB, fail over 5 MB: split heavy per-entity data into files the page loads on demand). Writes are tagged
`source=workflow` with the job as producer; an opt-in `index.html` uploads only when it changed.

## Guardrails (each one has broken a real job)

- `compute: fargate` for the publish step: only the Fargate task role may write most `srsinvest-apps` prefixes.
- Build and publish in ONE step when the payload is large: Step Functions state is capped at 256 KB, and steps share
  no disk.
- `notify` and choice steps cannot read a Fargate step's output; raise on failure instead of returning a flag.
- A CTAS reports `rows_affected = 1`, so it cannot gate on zero rows; `min_rows` in publish() does.
- Fully qualify every table (`SRS_MCP.<SCHEMA>.<TABLE>`); set role and warehouse in the workflow's `snowflake:` block.
- Never run a local publisher and the job against the same key at once: the last writer wins, silently.
- Ship with `enabled: false`; run `python scripts/run_workflow.py <job> --step <publish step> --mode local
  --args '{"dry_run": true, "out_dir": "/tmp/<slug>"}'`, preview with `scripts/local_dev/html_preview/html_preview.py --open`,
  merge, run the step once remotely (merging does not republish), check the live page, then enable the job and update
  the category CLAUDE.md in the same PR as the `enabled` flip.
- Scheduled failures are silent until the 12:00 UTC digest; the Workflow owner watches it.

## Insights (optional)

A Workflow page under a sector root (`<sector>/<slug>/`, never `s3-browser/`) can also store its
takeaway in the insight feed `SRS_MCP.DATA_INSIGHTS`, so the read can be queried by ticker without
opening the page. Offer it when the page has a headline read. The recipe (a pure
`insight_template.py`, the insights built into the publish step's JSON, a Fargate `write-insights`
step and its test) is in `workflows/CLAUDE.md`, "Writing a dashboard's insights". The sidecar then
lists `SRS_MCP.DATA_INSIGHTS` under Outputs, with its `dashboard_id` and tags.

## The sidecar for a Workflow page

`dashboard_type: workflow`, and `workflows` listing the job (and every other repo workflow that writes a file the
page reads). The body names each workflow with one clause on what it does, and gives every table, file and API the
page's numbers come from as an exact location in Data locations and Data flow (`references/srsdoc.md`). Never copy
the schedule, steps or SQL: the docs page's Workflows sidebar shows them live from the job's definition. If a person
also feeds the job (a manual upload, a manual run), that goes in the body's "Routines and manual steps" section, in
full, because no definition exists for it. When you change the job in a way that alters what a number means or
where it comes from, add a changelog entry (with `by`) to the sidecar in the same piece of work.
