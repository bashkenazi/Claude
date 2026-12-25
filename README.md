# Claude jobs

Scheduled Claude Code jobs. Each job lives under `jobs/<name>/` with its own README; shared agents and skills live under `.claude/`.

- [`jobs/sellside-extractor`](jobs/sellside-extractor/README.md) — Sell-Side Daily Research Extractor (OneDrive broker PDFs → Supabase + Notion).
- [`jobs/markets-weekly`](jobs/markets-weekly/README.md) — Markets weekly: macro + technical indicators, market-direction and cyclicals-vs-defensives read (Bloomberg history + FactSet → Supabase + Tech Daily Markets tab).
- [`jobs/ai-overview`](jobs/ai-overview/README.md) — AI tab redesign prototype: 24-hour summary, per-area dashboards and read tracking (Tech Daily page db + Supabase → artifact).

## AI knowledge pack

[`ai-knowledge/`](ai-knowledge/README.md) is a portable export of every skill, the house rules (`AGENTS.md`) and docs on how the system is structured (sources, Supabase tables, Notion, connectors), for use with any AI assistant (OpenAI Codex/ChatGPT, Claude, others).
