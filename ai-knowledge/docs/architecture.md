# How the system fits together

Bobby's research system has four layers: **sources → skills → stores → outputs**. Skills are the logic, and
everything else is somewhere data lives. An AI that can reach the same connectors can run the same skills.

```
SOURCES                         SKILLS (skills/)                       STORES                    OUTPUTS
───────                         ────────────────                       ──────                    ───────
Outlook folders ─────┐          Digests (daily):                       Supabase                  Bobby Tech Daily
 Tech Specialist,     │           tech-email-digest-new,               (research_evidence,        (dashboard page)
 Research, SemiAnalysis,│         research-folder-digest,               meta_*, earnings_*, ai_*) apps.srsinvest.com
 Poojan/Rebecca/Adish │           semianalysis-digest,                                           pages
OneDrive              │           analyst-folder-extractor,   ──► Datapoint ──► Notion          Notion pages under
 Daily Research PDFs, ├──────►    sellside-folder-digest,          Filter       (thesis pages,    Anthropic / OpenAI /
 Master comps, models │           alphasense-digest,                            call notes,       Openclaw Output
SRS MCP               │           alphasense-expert-calls,                      Companies DB,     Outlook drafts
 Quartr, BWG, Third   │           bwg-digest, earnings-transcript-digest,       output pages)     to Karthik
 Bridge, AlphaSense,  │           twitter-digest, meta-call-notes              S3 srsinvest-apps  Excel QRs, PDFs
 Visible Alpha,       │         Single-name: earnings-review, initiation,      (dashboard data)
 Snowflake            │           meeting-prep, company-checklist, ...
FactSet, Insider Score,│        META agents: meta-manager → thesis owners,
 Canary, YipitData,   │           numbers, street, technicals, scout, ...
 ETR, Ramp            │         Screens: comps-screen, consensus-revisions,
Notion (Grok bot pages│           meta-short-screen, thirteenf-tracker
 , call notes)        ┘         Standards: datapoint-filter, presentation,
                                  srs-bootstrap, tech-daily-standard
```

## 1. Sources

| Source | What it holds | How it is reached |
|---|---|---|
| Outlook subfolders | "Tech Specialist", "Research", "SemiAnalysis", plus folders named Poojan, Rebecca and Adish | Microsoft 365 connector |
| OneDrive | "Daily Research" broker PDFs; Master comps (trading comps CSV export); "Supply Demand Models / Latest Models" Excel files; SRS Excel models | Microsoft 365 connector |
| SRS MCP (internal server) | `srs_documents` (Quartr transcripts, filings, slides; BWG; Third Bridge; Cleveland; Retail Eye); AlphaSense (`alphasense_genai`, `alphasense_doc_search`); Visible Alpha (`va_company_data`); `snowflake`; `s3` (apps.srsinvest.com); `skills_manager`; Notion and Slack upload helpers | SRS MCP connector (SRS data team) |
| FactSet | Prices, fundamentals, consensus history, calendar events, screens, ownership | FactSet connector |
| Insider Score (Verity) | Form 4s, 10b5-1 plans, buybacks, ATMs, lockups, 13F funds, filings diffs, proxies | Insider Score connector |
| Canary | Accounting and fraud flags, KPI history, 13F, podcasts | Canary connector |
| YipitData, ETR, Ramp | Alternative data: card and web data, IT spending surveys, corporate spend | Their connectors |
| Notion | Grok bot output pages (X List Monitor, GPU Rental Digest, AI Politics Tracker, ...); team call-notes databases; feedback pages | Notion connector |
| Snowflake | Everything else SRS licenses (Revelio workforce, BWG view, earnings feed, and others). Run the discovery query in `skills/srs-bootstrap/references/snowflake.md`. | SRS MCP `snowflake` |

## 2. Skills (the logic)

There are 60 skills; see `skills/INDEX.md`. They fall into these families:

- **Standards** that other skills load:
  - `srs-bootstrap`: source routing
  - `datapoint-filter`: what counts as evidence
  - `presentation`: output style
  - `tech-daily-standard`: dashboard build rules
  - `apps-dashboarding`: publishing pages.
- **Digests** (mostly scheduled daily). Each reads one source, filters it and loads to `research_evidence`,
  then writes a Notion summary page.
- **Single-company work**:
  - `earnings-review`, `initiation-optimized`, `meeting-prep`, `management-prep`, `company-checklist`
  - `elevator-pitch`, `insider-selling`, `pay-governance`, `filings-diff`
  - `quarterly-review` (Excel), `qr-cases-valuation`, `chart-annotator`, `catalyst-calendar`, `thesis-watch`.
- **Screens and industry work**:
  - `comps-screen`, `consensus-revisions`, `idea-generator`, `thirteenf-tracker`
  - `industry-cycle`, `supply-demand`, `operating-comps`, `ai-forecast`.
- **META multi-agent system**:
  - `meta-manager` sweeps everything new, creates tasks, dispatches workers, ranks callouts and flags emails.
  - Workers: `meta-thesis-owner` (one per portfolio name), `meta-numbers`, `meta-street`,
    `meta-technicals`, `meta-macro`, `meta-altdata`, `meta-readthrough`, `meta-short-screen`, `meta-scout`,
    `meta-universe`, `meta-call-notes`.
  - `meta-boss-email` drafts the weekly Update and same-day emails to Karthik.
  - The shared contract (IDs, tables, the 14-name portfolio) is in
    `skills/meta-manager/references/meta-contracts.md`.

### Feedback loop

Bobby tunes the skills without editing them. On the Notion **OpenClaw Agent Feedback** page
(`576c595f491082d689e581151461103e`), the toggles hold:

- Global Feedback
- per-skill feedback
- the Datapoint Filter master text and its nine calibration parts.

Skills read this page at the start of each run. Precedence: Bobby in the conversation > a skill's dated
named overrides > Notion feedback toggles > the skill file.

## 3. Stores

| Store | Holds | Detail |
|---|---|---|
| **Supabase** `hftouzahniiwigcchvje` | All structured data: datapoints, scores, earnings, META state, ideas, AI buildout tracker, macro | `docs/supabase.md` |
| **Notion** | Human-readable outputs and team notes: per-company thesis pages, call notes, Companies DB (tiers), Ideas Pipeline DB, digest pages | below |
| **S3 `srsinvest-apps`** | Dashboard pages and their data files, served at apps.srsinvest.com (SRS sign-in) | `skills/apps-dashboarding` |
| **This repo** | Scheduled job code (`jobs/`), the earnings monitor (`dashboards/`), this knowledge pack | `README.md` at repo root |

### Key Notion pages and databases

All IDs are in `skills/meta-manager/references/meta-contracts.md`. Any ID shaped `xxxa883333de...` is
retired; resolve it through the Link Sheet.

| Item | ID |
|---|---|
| Anthropic Output (Claude and Grok output pages) | `2d0c595f4910838a82bf0110e2694937` |
| OpenAI Agent Output (where an OpenAI assistant should write) | `ca5c595f4910834d9a95812866d36f22` |
| Openclaw Output | `5d4c595f491082e0bcc101c9f87615e0` |
| OpenClaw Agent Feedback (feedback toggles, filter master) | `576c595f491082d689e581151461103e` |
| SRS Workspace Link Sheet (old ID → new ID map) | `421c595f491081bebdd1ff2f165817df` |
| Companies DB (tiers 1-3) | `collection://dafc595f-4910-83ae-854b-87195fe454aa` |
| Ideas Pipeline DB | `collection://92fc595f-4910-8313-8fbc-875c7bde9b79` |
| Call notes | BA Master Call Notes, RC Call Notes, Poojan's Call Notes, Team Call Notes, Adish's company pages (see `skills/meta-call-notes`) |

## 4. Outputs

- **Bobby Tech Daily** is the main daily dashboard. Its tabs include Today, Stocks, AI, Markets, Ideas and
  META. It is built per `skills/tech-daily-standard`. It was a Claude artifact; the data behind it is in
  Supabase (`tech_daily_snapshots`, `meta_*`) and S3.
- **Notion digest pages**: one per digest run, under the Output parents above.
- **Outlook drafts** to Karthik. These are always drafts, never sent automatically.
- **Excel and PDF files**: quarterly reviews, initiation reports.

## 5. Scheduled routines

Claude Code scheduled tasks run the daily digests, the weekly screens and the META manager. The job code is
in `jobs/`: `sellside-extractor`, `markets-weekly`, `ai-overview`, `today-stocks`. A Grok bot separately
publishes X/Twitter and AI-news pages to Notion, which `twitter-digest` and `meta-manager` sweep.

To run these on another platform, recreate the schedule there, for example with ChatGPT scheduled tasks or
Codex cloud tasks. Point each run at the same skill and at that platform's Notion output parent.
