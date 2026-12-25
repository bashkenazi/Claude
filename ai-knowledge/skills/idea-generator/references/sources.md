# Source Recipes

Pick the recipe that matches what Bobby pointed at. If nothing matches, use **Anything else**. Load deferred tools
with `tool_search` before calling them. For Outlook folders, read by folder ID: sender and domain searches often
return zero results even when emails exist. If a folder ID fails, call `mcp__Microsoft_365__read_resource` on
`mail:///folders/` to find the current ID, use it, and flag the change in the page header.

## Tech Specialist folder
- Default window: trailing 24 hours (Monday: since Friday 00:00 ET).
- `mcp__Microsoft_365__outlook_email_search` with `folderName: "Tech Specialist"`, `afterDateTime`,
  `beforeDateTime` (UTC), `limit: 25`, no query. Page with `offset`.
- Read bodies with `mcp__Microsoft_365__read_resource` on `mail:///messages/[message-ID]`.
- Triage from subject and preview: skip event invites, call reminders, surveys, buy-side bogey results, and desk
  flow notes with no company content. Read Substack/TMTB wraps in full.
- Ignore forwarded prior-day editions below a "From:/Sent:" line.

## Research folder
- Default window: trailing 24 hours (Monday: since Friday 00:00 ET).
- Folder ID:
  `AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQB-DsGDSHvhSIf7qwd1XBfUAAPlPT-HAAA=`
- `mcp__Microsoft_365__read_resource` on `mail:///folders/[folder-ID]` to list, then each message by ID.

## SemiAnalysis folder
- Default window: trailing 7 days.
- Folder ID:
  `AAMkAGQ5ODFiYWI0LTE5ODgtNGRkNC1iNGU2LWY5ZDRhYTRkZGZlNgAuAAAAAACuO7JIDRxEQJYNZf4XtpXJAQB-DsGDSHvhSIf7qwd1XBfUAAVFx8cwAAA=`
- Sender: email@semianalysis.com. Same read pattern as the Research folder.
- SemiAnalysis pieces are long. Read for the driver, the magnitude, and who wins and loses; skip methodology.

## AlphaSense (broker research and expert calls)
- Default window: trailing 24 hours.
- Read the `alphasense` skill first and follow it. Use `alphasense_doc_search` to list documents (by company,
  theme or date range) and `alphasense_genai` to extract. Batch document IDs into as few GenSearch calls as the
  skill allows.
- Ask GenSearch for: rate-of-change drivers, estimate changes and their reasons, competitive shifts, pricing,
  share, and what the author thinks the Street is missing.

## Quartr / company documents (transcripts, filings, slides, channel checks, expert calls)
- Default window: latest earnings call plus conference transcripts from the last 90 days.
- Read the `srs-documents` skill first and follow it. Use `srs_documents` as the single entry point.
- For a theme ("who is gaining share in X"), pass `topics=[...]` with a generous `num_periods`.
- Needs tickers or a theme. If Bobby gave neither, use the Companies DB Tier 1–2 names.

## Web
- Default window: last 30 days, unless Bobby names one.
- `web_search` with short, varied queries on the theme or names Bobby gave; `web_fetch` the substantive pages.
- Prefer primary sources (company releases, filings, trade press) over aggregators. Every web-sourced idea must
  name the page it came from.

## Anything else (pasted text, uploaded file, a URL, a Notion page, a Slack channel)
- Pasted text or upload: work from it directly; use the `file-reading` skill for uploads not in context.
- URL: `web_fetch` it.
- Notion page: `mcp__Notion__notion-fetch`.
- Slack: `mcp__Slack__slack_read_channel` or `slack_search_public_and_private`.
- If a source needs a connector that is not available, say which one and stop.

## Data inputs (every run): trading comps and chart packs

These two load on every run alongside whatever source Bobby named. They supply numbers and technicals, not
ideas (see SKILL.md).

**Reaching the files.** If this session is linked to Bobby's computer, use the device tools on the two OneDrive
folders (paths in SKILL.md "Fixed references"): `device_list_dir` to list, `device_stage_files` to copy into the
workspace (they land under `/mnt/user-data/uploads/<folder>/`). If a folder isn't connected, request it once
with `device_request_folder_access`. If the session isn't linked, use the Microsoft 365 connector:
`sharepoint_search(query="Master Comps", fileType="csv")` and `sharepoint_folder_search(name="Charts")`, then
`read_resource` (CSV pages are saved to files; pass every page file to `parse_comps.py`). PDFs that can't be
staged as files are skipped; say so in the header.

**Trading comps.** Take the newest CSV whose name starts with "Master Comps" (case-insensitive) by modified
time, ignoring the `Drafts` subfolder. If only an `.xlsx` is newer than the newest CSV, use the CSV and note that
a newer workbook exists unexported. `parse_comps.py` health check: if the key columns (7D, 30D, P/E, revisions)
are more than 25% errors, or more than 20% of rows still show `#N/A Requesting Data`, the export was saved
before Bloomberg finished; don't use it for numbers, fall back to FactSet, and tell Bobby to re-export.

**Chart packs.** Every PDF in the Charts folder (file names are opaque, e.g. `instOf_<id>.PDF`; each is one
theme basket). `chart_tickers.py` reads only the security names from the PDF text and maps Bloomberg exchange
codes to FactSet IDs. Never render or read the chart images: the overlay is computed from fresh prices in
`technicals.py`, which is faster, exact and current. If `unmapped` is non-empty, try those names in FactSet
by ISIN or name, or list them in Inputs as not priced.

If Bobby names "charts" as the source itself, follow the "Charts only" branch in SKILL.md Step 0.2. If he
names the comps file as the source, point him to `comps-screen`.

## Multiple sources in one run
Bobby can combine sources ("Tech Specialist and SemiAnalysis, last 3 days"). Run each recipe, write all candidates
to the same notes file, and merge duplicates across sources before classifying.
