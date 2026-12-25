# AI knowledge pack: Bobby Ashkenazi (SRS)

This folder holds everything an AI assistant needs to work the way Bobby's Claude setup works: the skills
(step-by-step workflows), the house rules, and a map of where data lives. It is written for **any** assistant
(ChatGPT or Codex, Claude, Gemini or another) and for people.

**Confidential.** It names SRS portfolio positions, internal systems and IDs. Keep this repository private
and get SRS approval before loading it into any AI vendor.

## Start here (for an AI assistant)

1. Read [`AGENTS.md`](AGENTS.md): who you are working for, the house rules and the output style. It applies to every task.
2. Read [`docs/architecture.md`](docs/architecture.md): the systems (sources, skills, Supabase, Notion, dashboards) and how data flows between them.
3. When a task matches a skill, find it in [`skills/INDEX.md`](skills/INDEX.md) and follow its `SKILL.md`.
4. Before reading or writing the database, read [`docs/supabase.md`](docs/supabase.md).
5. Claude-specific tool names in the skills (`mcp__FactSet__...`, "Agent tool", "artifact") are translated in
   [`docs/tools-and-connectors.md`](docs/tools-and-connectors.md) and [`docs/porting-guide.md`](docs/porting-guide.md).

## Layout

| Path | What it is |
|---|---|
| `AGENTS.md` | Portable standing instructions. Codex reads `AGENTS.md` automatically; paste it into ChatGPT custom instructions or a Project, or into any other assistant's system prompt. |
| `skills/<name>/SKILL.md` | 60 skills in the open Agent Skills format (YAML front matter + Markdown, with `references/`, `scripts/` and `assets/` beside them). Codex and ChatGPT Skills read this format directly. |
| `skills/INDEX.md` | One-line description of every skill, the connectors it needs and the Claude-only features it uses. |
| `agents/` | Two sub-agent definitions (sell-side PDF extractor and datapoint filter pass) used by `sellside-folder-digest`. |
| `docs/architecture.md` | System map: sources → skills → stores → outputs, plus the key Notion pages and IDs. |
| `docs/supabase.md` | Every Supabase table: what goes in it, who writes it, who reads it. |
| `docs/tools-and-connectors.md` | Every connector and data source, and what each Claude tool name refers to. |
| `docs/porting-guide.md` | How to load this pack into OpenAI (ChatGPT, Codex) and other assistants, and what to rewrite. |
| `scripts/build_index.py` | Regenerates `skills/INDEX.md`. |

## Where the skills come from, and keeping this current

The master copies of the skills live in the **SRS skills marketplace** (edited with the SRS MCP
`skills_manager` tools). This folder is a snapshot taken **2026-12-25**. To refresh it, re-export the skills
(in a Claude Code session they are synced to `~/.claude/plugins/synced/<org>/<plugin>/skills/`), copy them over
`skills/`, run `python3 ai-knowledge/scripts/build_index.py`, and commit.

The `-old` skills (`thesis-builder`, `datapoint-organizer`) are superseded but kept for reference.
