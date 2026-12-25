# Publishing pages to apps.srsinvest.com

`srsinvest-apps` is the bucket behind `apps.srsinvest.com`. The `s3` tool has no bucket parameter; `key` is
the full key from the bucket root. Run `s3` `my_access` to see which folders you may read, write and delete.

## Where a page goes

| Need | Key | How |
|---|---|---|
| Testing, a one-off, or work in progress, for you or to share a link | `s3-browser/personal/<me>/<slug>/index.html` | `s3` `upload`. `<me>` becomes your folder. Everyone at the firm can read it; it is never a tile. Move it to your sector folder when it is ready. |
| Shared with your sector team, kept and edited in place | `s3-browser/<sector>/<slug>/index.html` | `s3` `upload`. Only sectors assigned to you are writable. Versioned 180 days. Appears as a tile automatically. Also the default home for a data-team page, including one a workflow refreshes (the job writes `data.json`, people edit the page). |
| Refreshed by a job with heavy preprocessing and no hand-editable page (it builds the HTML, or a spec a repo app renders), a `general` page, or a sector-root key the user asked for | `<sector>/<slug>/` (e.g. `/general/cleveland-research/`) | Data team only: a workflow in the srs repo writes it, via a pull request. Do not hand-edit what the job writes. An HTML page there appears as a tile automatically; a spec a repo app renders needs a `config/site_catalog.yaml` entry. |
| Trade-ops desk data (commissions, reconciliations, broker or client detail) | `trade-ops/general/<slug>/index.html` | `s3` `upload`, trade-ops and admin only; read by trade-ops, admin, compliance, ir and finance. Appears as a tile on `/trade-ops/general/` automatically, drafts included, under its sidecar `subsection` (default `General`); no site-catalog entry. |

Sectors: ai, internet, apac, software, mobility, healthcare, consumer, general, media (and the desk-only `trade-ops`, which has no `s3-browser/` folder). Every one but `general`
has an `s3-browser/<sector>/` folder that people assigned to it can write. Pages under a
discovered sector become tiles from their own `<title>`; do not ask for a site-catalog entry. Who reads and writes
each folder, per role, is the table at the top of `SKILL.md`; `s3` `my_access` is the final word.

Prefer one folder per dashboard (`<slug>/index.html`) over a loose file. The slug is the dashboard's folder name,
lowercase kebab-case (`loan-market-share`); it is part of the URL, so keep it once shared. A sidecar sits beside its
page: `<slug>/index.html.srsdoc`.

## Writing the page

- **One HTML file, its data in JSON files beside it, never inlined.** Every table or series the page shows lives
  in a JSON file in the page's folder: one `data.json`, or one file per block (`prices.json`,
  `va_consensus.json`) when the blocks come from different sources, refresh separately, or one file would pass
  2 MB. Each file is one object, `{"generated_at": "<ISO UTC>", "<block>": [rows]}`, never a bare array, and a
  block name appears in one file only. The page lists them in the template's `DATA_FILES` and fetches them with relative URLs. This holds for a
  hand-built Snapshot as much as for a workflow page: the HTML stays small enough to edit inline, a refresh or a
  new source touches only a JSON file, and a reader can download the data. The proxy's content-security policy
  (`connect-src`) lets a page fetch only from its own folder and below: `fetch('data.json')` or
  `fetch('data/2026-10.json')` from `ai/foo/index.html` works; anything outside `ai/foo/` fails. Small fixed
  config (labels, colours, a list of five tickers) may stay in the page's code.
- **`<meta charset="utf-8">`** in `<head>`. Without it, every em dash and accent is garbled.
- **`<title>` only.** Do not add `<meta name="description">` to a new page: the sidecar's `subtitle` is the
  description.
- **External scripts and styles** load from any https host (the policy has no script or style allowlist).
  Stick to well-known CDNs such as `cdnjs.cloudflare.com` or `cdn.jsdelivr.net/npm/`, pin an exact
  version, and prefer inline JS. Every CDN `<script>`/`<link rel="stylesheet">` must carry
  `integrity="sha384-<hash>" crossorigin="anonymous"` (hash the exact URL:
  `curl -sL <url> | openssl dgst -sha384 -binary | openssl base64 -A`; `check_external_script_integrity.py`
  enforces it in the repo). The one shared stylesheet is the theme, below; the page's own CSS stays inline.
- **The theme.** Every dashboard links one theme version, `/~srs/themes/<theme>/v<N>/theme.css` and `theme.js`
  (`themes/README.md`). They are repo-owned, built into the site's server and frozen per version; never upload
  or copy them into the page. The templates link them, with a small inline fallback so a downloaded copy stays
  readable without them. `html_preview.py` serves the same files from the repo.
- **Start from the theme's template** (`page-template.html` for SRS Default, `themes/srs-finance.html` for SRS
  Finance): the theme (Light / Dark follows the site frame's icon), a
  sortable and filterable table, one Chart.js chart, the "Data as of" stamp and an error banner. Keep its structure; replace the
  `FILL-IN` parts and the sample data (which is inline only so the template opens on its own: delete it).
- **Size budget.**

  | What | Limit | Why |
  |---|---|---|
  | The page (HTML, CSS, JS, no rows) | under 60 KiB | fits the fast inline `upload` (fails over 128 KiB) and `download` (inline up to 64 KiB) |
  | Each JSON data file | warn over 2 MB, fail over 5 MB | page load time; the shared publisher enforces it for jobs |
  | Heavier data | split into per-entity files the page fetches on demand | stays in the page's folder, so the CSP allows it |
  | Any object | never near 50 MB | the proxy refuses larger objects |

  Write data files with code (`json.dump(..., separators=(",", ":"), allow_nan=False)`), never by retyping them, and upload them
  with `upload_large`.
- **Moving files.** Both paths work in Claude Code and in claude.ai, where the `curl` runs in the code-execution
  sandbox.

  | Action | Inline (into or out of the conversation) | Signed `curl` that bypasses the conversation |
  |---|---|---|
  | Read | `download` returns text inline up to 64 KiB | over 64 KiB, or with `to_file=true`, `download` returns a `curl` instead; no size cap (tested to 10 MiB) |
  | Write | `upload` sends the text you type; refused over 128 KiB | `upload_large` returns a `curl` that sends a file on disk, or with `files` one script for several; up to 50 MiB each |

  - **Small files (up to about 20 KiB), and sidecars:** inline. `download`, edit, `upload`. It is the quickest
    route and arrives byte for byte.
  - **Larger pages:** retyping gets slow (minutes for 64 KiB), so `download` with `to_file=true`, edit the file
    with code (`sed`, Python) and put it back with `upload_large`. Over 64 KiB this is the only way to edit.
    Retyping also turns Windows line endings (CRLF) into LF, harmless for a page but not byte-exact.
  - **A file already on disk:** `upload_large`; never paste its contents into `upload`.
  - **Several files at once:** `upload_large` with `files` (a list of `{key, size_bytes, sha256}`, plus
    `if_match` on every entry or none) and `download` with `keys`, up to 5 files each (split a larger set into several calls), return one short script
    instead of one `curl` per file. Every key is checked before anything is signed. Run the upload script from
    the folder holding the files (each file's path is its key relative to the files' common folder); the
    download script recreates that layout under the current folder.
  - **A whole folder:** `copy` or `move` with `key` and `dest_key` both ending in `/` (up to 50 objects). Data
    files go first, then pages, then sidecars; anything that could not be moved is listed under `failed`.
  - **Run a signed command exactly as given.** A 403 (`SignatureDoesNotMatch`, `AccessDenied`) means it was
    mistyped: call the action again for a fresh one rather than editing it. It expires after 15 minutes. If you
    need to confirm an `upload_large` landed, `info` the key: its `etag` is the file's MD5.
  - **Query results never reach the sandbox as a file.** Rows from `snowflake` or another tool are in the
    conversation only, so anything built from them is retyped: aggregate in SQL first (hundreds of rows, not
    tens of thousands).
- **Key names.** Each segment matches `[A-Za-z0-9][A-Za-z0-9._-]*`: no spaces, no leading dot.

## Preview before it goes live

- **A new page:** its home is `s3-browser/personal/<me>/<slug>/` and that folder is the preview: upload the data
  files, the page and the sidecar there and give the user
  `https://apps.srsinvest.com/s3-browser/personal/<me>/<slug>/index.html`. It runs under the real proxy and sandbox and
  creates no tile. No draft folder is needed.
- **An edit to a page that lives elsewhere:** upload the page (and every data file it reads) to
  `s3-browser/personal/<me>/drafts/<slug>/` and give the user
  `https://apps.srsinvest.com/s3-browser/personal/<me>/drafts/<slug>/index.html`. It runs under the real proxy and
  sandbox and creates no tile. When the user approves, `upload` the same bytes (page and any data file) to the
  final key, with `if_match` = the live object's etag when one exists, and delete the draft. A brand-new key may
  be `copy`'d from the draft instead, but never copy over a live page: `copy`'s `if_match` checks the source. Drafts are readable firm-wide, like every personal page. The proxy
  can serve a cached copy for about a minute after an upload.
- **Claude Code:** `python3 scripts/local_dev/html_preview/html_preview.py --open <page>` against live data (it
  does not enforce the CSP, so still check the draft URL before a first publish).
- Never use an Artifact as the test page.

## Overwriting safely

`upload` replaces an existing object, and there is no review. The bucket keeps old versions 180 days. So:
1. `download` (or `info`) the object and note its `etag`.
2. Edit.
3. `upload` with `if_match` = that etag. If it is refused, someone changed the file: download again, merge,
   retry. Never retry without `if_match` to get past a refusal.

This applies to sidecars as much as pages.

## Going back to an earlier version

Only when the user asks for it; do not suggest it. To look at an old version, the page's "Dashboard history"
gear is enough. Going back works for files under `s3-browser/` and the sector roots, and is an ordinary
`upload`:

1. `s3` `info` with the key and `versions=true` lists the versions by time (`at`) and the live copy's
   `current_etag`. Confirm the time with the user.
2. `download` with the key and `at=<that time>` returns the version that was live then (it changes nothing).
3. `upload` those bytes to the same key with `if_match` = `current_etag`. Restore the page's data files at the
   same `at` first, and add a changelog entry to the sidecar rather than restoring it.

You need write access to the key. Never do this to a file a job or deploy writes (`source=workflow` or
`source=deploy`).

## Other rules

- **Provenance.** Every `upload` is tagged with who wrote it automatically. Pass `routine` only when a scheduled
  Claude routine, not a person, is publishing: its short lowercase name (e.g. `research-digest`). A routine that
  publishes from a shell uses `aws s3api put-object --tagging "routine=<name>&uploaded_by=<owner>&source=cli"`,
  never `aws s3 cp` (it cannot tag; untagged objects could be deleted). The tile's Type itself comes from the
  sidecar's `dashboard_type`.
- **Objects a job or deploy writes** (`s3` `info` shows `source=workflow` or `source=deploy`): never hand-edit
  them; the next run overwrites the edit.
- **Links.** Share `https://apps.srsinvest.com/<key>`. Under `s3-browser/` the page's URL ends in `index.html`
  (the folder URL is the S3 Browser's file list); elsewhere a folder dashboard's URL ends in `/`. Use real query
  parameters, not `#` routing.
- **Sector tiles.** A page directly under a sector or one folder below becomes a tile. Put archives deeper
  to exclude them. A sector's own `index.html` is its hub; do not overwrite it.
- **Do not hand-upload to a repo-deployed app** (anything shipped from the srs repo: the SPAs, `podcasts/health/`).
  The next merge would overwrite it. Only data-workspace pages are edited in the bucket.
- **Reading a page back** to edit it: `download` returns UTF-8 text inline up to 64 KiB. A larger page comes back
  as a signed `curl`: run it, edit the saved file, and put it back with `upload_large` (see "Moving files").
  Keep sidecars under 64 KiB: the validator rejects a larger one.
