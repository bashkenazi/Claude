# Claude jobs

Scheduled Claude Code jobs. Each job lives under `jobs/<name>/` with its own README; shared agents and skills live under `.claude/`.

- [`jobs/sellside-extractor`](jobs/sellside-extractor/README.md) — Sell-Side Daily Research Extractor (OneDrive broker PDFs → Supabase + Notion).
- [`jobs/markets-weekly`](jobs/markets-weekly/README.md) — Markets weekly: macro + technical indicators, market-direction and cyclicals-vs-defensives read (Bloomberg history + FactSet → Supabase + Tech Daily Markets tab).
- [`jobs/ai-native-arr`](jobs/ai-native-arr/README.md) — AI-native ARR: latest ARR estimate, growth and last valuation per AI-native company from the SRS ARR claims ledger (→ Supabase + Tech Daily AI tab).
