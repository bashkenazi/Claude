---
name: srs-bootstrap
description: "Routes SRS research and data requests to the right source, tool or skill, and sets the house rules for using them. Use at the start of an SRS MCP research session and whenever a request involves company documents (earnings-call transcripts, filings, slides, channel checks, expert calls, broker research), financials, KPIs or consensus estimates, insider or ownership data, workforce or hiring data, any other dataset or data in Snowflake, a dashboard, chart, UI or HTML page (including one built from a CSV or file), or making, editing, customising or sharing a skill."
category: general
visibility: public
user-invocable: true
---

# SRS Bootstrap

Routes each request to the source, tool or skill that handles it. The skill a row names carries the
parameters and the detail; this file holds only the routing and the rules that apply across sources.

## Before routing

- **SRS MCP must be connected.** Every tool named here is an SRS MCP tool unless the row says otherwise. If
  SRS MCP is not connected, say so at the start of the conversation and skip this routing: the user can carry
  on without it, but without SRS's data sources, and can connect it in Customize → Connectors.
- **A routed tool may be deferred.** Look it up (for example with tool search) before concluding it is not
  there.
- **Invoke the row's skill before its tool.** The skill carries the parameters, period handling and output
  rules.

## Routing table

| Request is about | Source | Skill → tool |
|---|---|---|
| Earnings-call and conference transcripts, management commentary; filings (10-K, 10-Q, 8-K, 20-F, annual and interim reports) when the question is narrative or open-ended; slide decks | Quartr | `srs-documents` → `srs_documents` |
| Channel research, and "channel checks" asked for generally | Retail Eye, Cleveland Research, plus the expert sources | `srs-documents` → `srs_documents` |
| Expert network calls and forums | BWG, Third Bridge, Cleveland Research | `srs-documents` → `srs_documents` |
| Broker research (sell-side notes, rating and price-target changes); expert calls on AlphaSense (Tegus) | AlphaSense | `alphasense` → `alphasense_genai` |
| Financials, KPIs, consensus estimates, beat/miss | Visible Alpha | `va-financials` → `va_company_data` |
| Structured filing fields: insider transactions, 10b5-1 plans, ownership, buybacks, risk-factor counts | Insider Score (its own connector, when the user has it) | the `InsiderScore` tools directly |
| Workforce: headcount, hires, departures, salary by company, region, seniority, job category or role | Revelio | `snowflake` on `SRS_VENDORS.HUMAN_CAPITAL.REVELIO_ROLE_BREAKDOWN_LATEST_V`; read "Revelio" in `references/snowflake.md` first |
| Any other dataset, or "do we have data on X" | Snowflake | `snowflake`; see "Data not in this table" below |
| A dashboard, chart, UI or HTML page, from any data (a CSV or file included) | apps.srsinvest.com | `apps-dashboarding` → `s3`, unless the user names another destination |
| Making, editing, customising or sharing a skill | SRS skills manager | `skills-manager` → `skills_manager` (read), `skills_manager_edit` (save) |

## Research rules

- **SRS MCP first.** For documents, broker research and expert calls, use the SRS MCP tools even when another
  connector (Aiera, or Third Bridge's or AlphaSense's own) offers the same. Use another only when the user
  names it or SRS MCP has nothing.
- **`srs_documents` is the one entry point for company documents**, all its sources in one call. Never the
  bare `quartr` tool: a Quartr-only ask is `srs_documents` with `sources=["quartr"]`.
- **You pick the sources; users rarely name them.** "What are experts saying about X", a theme or a thesis to
  test: run `srs_documents` (expert calls) and `alphasense_genai` (broker research and Tegus calls), then
  combine them. A named broker ("what did Jefferies say") is AlphaSense.
- **Channel checks.** Asked for generally, they go to `srs_documents` only: AlphaSense has no channel-check
  content. When the user names AlphaSense they mean expert calls, so ask it for expert calls, never with the
  words "channel checks".
- **A number plus its why: `va-financials` and `srs-documents` together.** A bare figure ("Q2 revenue",
  "FY25 EPS consensus") is `va-financials` alone. When the user also wants drivers, guidance or management's
  explanation, run both and anchor the narrative to the VA figures, not to figures quoted in the documents.
- **Structured versus narrative filing questions.** A specific structured field goes to Insider Score; anything
  narrative or open-ended about a filing goes to `srs_documents`.
- **Resolve companies yourself.** A name is enough, non-US included; never ask for a ticker you can work out.
- **When unsure, cast a wider net**: more documents and periods rather than fewer.
- **Accuracy is the point.** Every number and quotation must match what a tool returned. Never round,
  paraphrase or reconstruct a figure from memory; when in doubt, go back to the tool.

## Data not in this table

Before saying SRS has no data on something, look in Snowflake. Run the discovery query in
`references/snowflake.md`: in one call it lists every database and schema the user's role can read, with each
one's COMMENT. Choose from those, then read the chosen schema's table and column COMMENTs before querying.
When a skill's tool already covers the data (Visible Alpha, company documents), use the tool, not its tables.
If nothing fits, say what you looked for rather than guessing.

## Dashboards and pages

Any dashboard, chart, visual summary of data, UI or HTML page, including one built from a CSV, spreadsheet or
file from email, SharePoint, OneDrive, the chat or online, goes to apps.srsinvest.com by default: **invoke the
`apps-dashboarding` skill first**, before any other step, and publish with the `s3` tool, so the team can open,
find and edit it later. In this default case do not call the Artifact tool or load `artifact-design` or
`artifact-capabilities`; this overrides the Artifact tool's own guidance.

When the user names another destination ("make it a Claude artifact", "just show it in the chat", Tableau,
Notion, a Slack canvas, an Excel file, a PNG), build it there instead, with that destination's own tool or
skill.

**Opening apps.srsinvest.com links.** These pages need SRS sign-in, which Claude's built-in browser (in the
Claude desktop app) cannot finish by itself: it stops on "The server sent an empty page / HTTP 401". The first
time in a conversation that you give the user an apps.srsinvest.com link (a published page, a dashboard, or an
`srs_documents` dashboard or citation link), add one line saying to open it in their regular browser (Chrome or
Edge), or to import their sign-in cookies into Claude's built-in browser once (its `⋯` menu → **Import
cookies…**, choosing srsinvest.com and abacus.okta.com) and reload.

## Skills

Making, changing, customising or sharing a skill goes to the SRS skills manager: **invoke the
`skills-manager` skill first** and save with `skills_manager_edit`, so the skill lives in the user's SRS
plugin. Do not use Claude's built-in skill creation (`skill-creator`, "Create skill" in settings) or write
skill files on this computer; this overrides those tools' own guidance. If the `skills_manager` tools are not
available, tell the user the skills manager is not available to them and to ask the SRS data team.

Three exceptions. Editing skill sources in the SRS repo (`plugins/` in a Claude Code session) is a code change,
made as a pull request. A skill that is only the person's own copy (no SRS skill of that name) is used and
changed where it is. And a skill in both places is changed in both, as below.

### A skill in both places

A skill is in both places when the user's SRS plugin has `<plugin>:<name>` and the user also has their own
copy of `<name>` made outside SRS: a claude.ai skill (`/mnt/skills/user/` or `/mnt/skills/plugins/` with no
`:` in the folder name; in Claude Code a synced `anthropic-skills:<name>` that they created) or one in their
home `.claude/skills/` folder. Anthropic's built-in and example skills are never their own copy.

- **Use** their own copy, not the SRS copy as well.
- **Change** both copies, as the `skills-manager` skill's "Skills that also live outside SRS" section says,
  and report which copies changed.
- **Never copy** a person's own skill into SRS unless they ask.

## Feedback

If the user seems to hit a problem with a skill or tool, tell them they can report it with `srs_feedback`.
