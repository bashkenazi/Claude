# Claude jobs

Scheduled Claude Code jobs. Each job lives under `jobs/<name>/` with its own README; shared agents and skills live under `.claude/`.

- [`jobs/sellside-extractor`](jobs/sellside-extractor/README.md) — Sell-Side Daily Research Extractor (OneDrive broker PDFs → Supabase + Notion).
- [`jobs/markets-weekly`](jobs/markets-weekly/README.md) — Markets weekly: macro + technical indicators, market-direction and cyclicals-vs-defensives read (Bloomberg history + FactSet → Supabase + Tech Daily Markets tab).
- [`jobs/risk-reward`](jobs/risk-reward/README.md) — Risk / reward: bear / base / bull for Tier 1–3 names (Visible Alpha drivers via Snowflake + live FactSet multiples → Tech Daily Stocks tab).
- [`jobs/model-qr-rollout`](jobs/model-qr-rollout/README.md) — Tier 1-3 rollout of the SRS-model quarterly review: model map, supplements and batch reports.
