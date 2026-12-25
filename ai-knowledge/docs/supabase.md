# Supabase: what goes where

- **Project:** `hftouzahniiwigcchvje` ("bashkenazi's Project"), `public` schema. This is the only project
  agents write to.
- **Do not write:** `wjpjpzdzpsauwjccxaec` ("Clawd Shared Memory"). It holds a small `shared_memory` table
  (about 60 notes from other bots) and an empty `automations` table.
- **Snapshot:** schema and row counts read live on 2026-12-25. Counts are approximate.
- **Access:** use the Supabase connector (MCP) or the Postgres connection string. Store keys only in your AI
  tool's secret store.

## The core idea

Most of the system is a pipeline:

1. Many **digest skills** read sources (broker PDFs, emails, transcripts, expert calls, X/Twitter, call
   notes).
2. Each candidate runs through the **Datapoint Filter** (`skills/datapoint-filter`).
3. Survivors are written as rows in **`research_evidence`**, one datapoint per row, tied to a company
   (`research_id`) and one of six investment fields.
4. Everything downstream reads `research_evidence`: theses, the META agents, Tech Daily, scores and emails.

```
sources ─► digest skill ─► Datapoint Filter ─► research_evidence ─► evidence_scores
                                   │                  │
                                   └─ held/cut rows   ├─► META agents (meta_* tables) ─► callouts, pitches, emails
                                      never loaded    └─► Tech Daily / dashboards (tech_daily_snapshots, S3)
```

## 1. Companies and datapoints (the heart)

| Table | What goes in it | Written by | Read by |
|---|---|---|---|
| `research` (about 1,000 rows) | One row per covered company: ticker, sector, theme, coverage status, priority, plus legacy wide columns (`growth_driver_1..5`, `risk_1..6`, ...). **`research.id` is the `research_id` used everywhere.** | Manual or one-off merges (`jobs/research-id-merges`) | everything |
| `research_directory` (view) | Clean subset of `research` (no wide columns). Use this to resolve ticker → `research_id`. | — | all digests |
| `companies` (about 1,000) | Older company master (`company_id`); `research.company_id` links to it. | — | legacy |
| **`research_evidence`** (about 37k) | **One kept datapoint per row.** Columns: `research_id`, `field_key`, `evidence_text` (compressed per the filter), `field_impact`, `event_date`, `primary_source` (who said it), `secondary_source` (where it reached us), `source_type`, `source_url`, `confidence`, `loaded_by` (skill name). | every digest (see below) | META, theses, Tech Daily, scores |
| `research_field_definitions` | Allowed `field_key` values. Active: `growth_driver`, `margin_driver`, `competition`, `risk`, `tam`, `shareholder_return`. Numbered keys (`growth_driver_1`, ...) are retired and map to these. | — | loaders |
| `research_evidence_timeseries` (view) | Evidence joined to company names, for time-series reads. | — | dashboards |
| `evidence_scores` (about 31k) | Model scoring of each evidence row: `score`, `magnitude`, `pillar`, `tier`, `publicity`, `inflection`, `change_type`, `theme_tag`, `customer`. `evidence_scores_staging` holds scorer output before validation. | idea-board and sellside jobs | idea board, theses |
| `company_score_history` (about 370k) | Daily per-ticker composite scores (growth, competitive, margins) from the scored evidence. | sellside-extractor job | Tech Daily |

**Values in `research_evidence`:**

- `field_impact`: `positive` (about 22k), `negative` (about 5k) or `mixed` (about 4.5k).
- `confidence`: `high`, `medium` or `low`.
- `source_type`: `sell_side`, `company`, `news`, `independent_research`, `twitter`, `evernote`, `substack`,
  `email` or `fintool`. It is a Postgres enum, so cast it with `::text` when you union it.
- `loaded_by`: the skill that wrote the row, for example `research-folder-digest`, `semianalysis-digest`,
  `sellside-folder-digest`, `earnings-transcript-digest`, `tech-email-digest-new`, `meta-call-notes`,
  `twitter-digest`, `bwg-digest`, `alphasense-digest`, `alphasense-expert-calls`, `earnings-review` or
  `analyst-folder-extractor`. Older rows have it null.

A **new AI should set `loaded_by` to its own skill name** (for example `openai-<skill>`) so its rows can be
told apart.

**Writing a datapoint:** follow the nine-field entry contract and staging steps in
`skills/datapoint-filter/SKILL.md`:

1. Resolve `research_id` from `research_directory`.
2. Check that the row is not a duplicate of recent evidence.
3. Insert only rows that passed the filter.

Backup and archive tables (`*_backup_20261103`, schema `research_migration_archive`) are history. Do not
write to them.

## 2. Earnings, KPIs and guidance

| Table | What goes in it | Written by |
|---|---|---|
| `earnings_prints` | One row per company per quarter: verdict, call tone, headline, summary, stock reaction, full review markdown. | earnings-review, earnings monitor |
| `earnings_metrics` | Line items per print: actual vs Street vs buy-side bogey, % differences. Links to `earnings_prints.id`. | earnings-review |
| `earnings_assessments` | Season-level summary per calendar quarter. | earnings monitor |
| `guidance_history` | Every guidance figure given, one row per date given, so revisions read across. | earnings-review, meta-numbers |
| `company_kpis` | Every metric a company reports, where it is disclosed and how often. | company-checklist, meta-numbers |
| `kpi_profiles` | Per-company revenue segmentation and disclosure profile. | company-checklist |
| `model_forecasts` (about 58k) | SRS model line items by scenario and period, with linked evidence ids. | meta-numbers, model loads |
| `opcomps_data` (about 8.6M), `opcomps_runs`, `opcomps_kpi_log`, `opcomps_latest` (view) | Operating comps: Visible Alpha KPIs by peer group, one run per refresh. | operating-comps |

## 3. META multi-agent system

META is the coordinator system (`skills/meta-*`). The contract for these tables is in
`skills/meta-manager/references/meta-contracts.md`.

| Table | What goes in it |
|---|---|
| `meta_runs` | One row per run of any `meta-*` skill (start, end, status, counts, Notion page). |
| `meta_tasks` | Task board: work items routed by meta-manager to thesis owners, scout and analysts. Deduped on `kind\|ticker\|source_ref`. |
| `meta_thesis_state` | Live thesis per portfolio name: stance, tenets, evidence scorecard, pending changes. |
| `meta_signals` | Structured signals: alt data, Asia prints, crowding, technicals, consensus, street, short flags, read-throughs. |
| `meta_snapshots` | Dated analysis per ticker and kind (`numbers`, `street`, `technicals`, `macro`; macro uses ticker `MACRO`). |
| `meta_callouts` | Ranked escalations for Bobby, with his acknowledge, act or dismiss feedback (this trains the ranking). |
| `meta_pitches` | Idea ledger: every long and short pitched, with price at pitch, for hit-rate tracking. |
| `meta_links` | Supply-chain graph (supplier, customer, competitor). Currently empty. |
| `meta_universe` | Global tech and industrials above 75mm USD ADV. Refreshed by meta-universe. |
| `meta_activity`, `meta_email_log` | Activity feed; boss-email drafts (drafts only, never sent). |

## 4. Ideas

| Table | What goes in it |
|---|---|
| `research_ideas` (about 8k) | Candidate long and short ideas and themes from idea-generator, the output sweep and Grok X Idea Scan. |
| `idea_board`, `idea_triggers`, `idea_universe` | Idea board: triggers fired per name and date, combined ranking, universe snapshot. |
| `idea_feedback` | Bobby's triage of recommended ideas (pursue, watch, pass, flip), written from the Tech Daily page. |

## 5. AI buildout tracker

| Table | What goes in it |
|---|---|
| `ai_entities`, `ai_deal_parties`, `ai_record_sites` | Canonical entities (parents, counterparties, lenders, SPVs) and who plays which role on each record. |
| `ai_financings` | Every AI-buildout financing (bonds, loans, project and SPV deals, ATMs, converts). |
| `ai_guarantees_obligations` | Guarantees, backstops, prepayments, lease and purchase obligations. |
| `ai_compute_contracts` | Compute capacity contracts (provider → counterparty, TCV, term, GW). |
| `ai_dc_sites` | AI data-center sites: location, developer, customer, MW, milestones. |
| `ai_financing_metrics`, `ai_funding_plans` | Quarterly debt, capex, FCF and RPO by company; management funding plans. |
| `dc_capacity_projects`, `dc_capacity_events`, `dc_capacity_sources`, `dc_capacity_forecast_snapshots` | US data-center capacity tracker (status, MW, change log, daily GW forecast). |
| `ai_model_estimates`, `ai_model_metrics`, `ai_model_estimates_latest` (view) | SRS AI Industry Model estimates and its metric dictionary. |
| `ai_arr_claims`, `ai_arr_entities`, `ai_native_valuations`, `ai_native_arr_latest` (view) | ARR and run-rate claims for AI-native companies, with valuations and EV/ARR. |

## 6. Markets, dashboards and run ledgers

| Table | What goes in it |
|---|---|
| `macro_series`, `macro_observations` | Monthly macro and market series (Bloomberg history spliced with FactSet). `jobs/markets-weekly`. |
| `market_regime_snapshots`, `market_signal_snapshots` | Weekly market-direction and cyclicals-vs-defensives scores and per-signal states. |
| `daily_moves` | Daily stock and group moves, each with the reason it moved. |
| `tech_daily_snapshots` | Payload per Tech Daily tab per day. |
| `thesis_tenets`, `thesis_tenet_evidence`, `thesis_topics` | Cross-company theses (for example the AI thesis): tenets, Bobby's view, and links to evidence rows. |
| `sellside_runs`, `sellside_file_ledger` | Sell-side PDF extractor: one row per run, one per OneDrive file (status, rows kept, held or cut). Used to diff new files. |
| `output_sweep_ledger` | Notion output pages already swept for datapoints and ideas. |
| `alphasense_gensearch_raw` | Raw AlphaSense answers, saved so a paid question is not asked twice. |

Unused or legacy: `financial_data`, `metrics`, `valuation_snapshots`, `tmp_ai_load_staging`,
`audit_20261103_bitmap`.

## Rules for any AI writing here

- Read the table first, then write the smallest change. Ask Bobby before DDL, deletes or bulk updates.
- Dedupe before inserting. Most tables have a `dedupe_key`, `ext_key` or natural key; use `ON CONFLICT DO NOTHING`.
- Never write a datapoint that failed the Datapoint Filter. Never write analyst estimates as evidence.
- Record which agent wrote each row (`loaded_by`, `source_skill`, `run_id`).
