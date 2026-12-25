# Porting guide: using this pack with another AI

## Before you start

1. **Get approval.** The skills belong to SRS and use licensed data. Ask SRS compliance and IT before loading
   them into OpenAI or another vendor (see `tools-and-connectors.md`, Data licensing).
2. **Decide on one home for the master copy.** Today that is the SRS skills marketplace. This folder is a
   snapshot. If you edit a skill for another AI, edit it here and in the marketplace, or the copies drift
   apart.

## OpenAI Codex (CLI, IDE or cloud)

The easiest target, because Codex reads this repository directly.

- Open or clone this repo in Codex. Codex reads `AGENTS.md` files from the directory it works in. To apply
  the house rules repo-wide, copy or symlink `ai-knowledge/AGENTS.md` to the repo root.
- **Skills:** Codex supports the same `SKILL.md` format. Copy or symlink the folders in `ai-knowledge/skills/`
  into the folder Codex loads skills from (`.codex/skills/` in the repo, or `~/.codex/skills/`). Check the
  current Codex docs for the exact path.
- **Connectors:** add each MCP server (SRS MCP, Notion, Supabase, FactSet, ...) to Codex's MCP config
  (`~/.codex/config.toml`) with credentials from IT. Keep secrets out of the repo.

## ChatGPT (web or desktop)

- **Custom instructions or a Project:** paste `AGENTS.md` into the Project's instructions. Upload
  `docs/architecture.md`, `docs/supabase.md` and `skills/INDEX.md` as Project files.
- **Skills:** upload the skill folders you use most (zip each folder) where ChatGPT accepts skills, or add
  their `SKILL.md` as Project files and ask "follow the <name> skill".
- **Connectors:** add Notion, Microsoft 365 and others from ChatGPT's connector list. For SRS MCP, Supabase,
  FactSet and others, add them as custom MCP connectors (developer mode). Each needs its server to accept
  ChatGPT as a client; IT sets this up.
- **Scheduled runs:** recreate the daily digests as ChatGPT scheduled tasks, or as Codex cloud tasks for the
  heavier ones.
- **Output location:** have OpenAI runs write Notion pages under **OpenAI Agent Output**
  (`ca5c595f4910834d9a95812866d36f22`). `meta-manager` already sweeps that parent.

## Other assistants (Gemini, Grok, local models)

Use `AGENTS.md` as the system prompt. Load `skills/INDEX.md` so the assistant knows what exists, then give it
the full `SKILL.md` when a task matches. Connect MCP servers if the assistant supports MCP. Otherwise give
it the data by hand.

## What to rewrite, in priority order

`skills/INDEX.md` lists each skill's connectors and Claude-only features.

1. **Skills that use subagents** (13: `alphasense-expert-calls`, `earnings-review`, `earnings-transcript-digest`, `elevator-pitch`,
   `initiation-optimized`, `meta-call-notes`, `meta-manager`, `meta-scout`, `quarterly-review`, `sellside-folder-digest`,
   `skills-manager`, `thesis-builder` and `thirteenf-tracker`).
   They fan work out to parallel workers. On a platform without that, tell the assistant to process items
   one at a time, most material first. The META contract already allows this (rule 4). Expect longer runs.
2. **Skills that use artifacts.** About 30 skills mention them, mostly to say where a result is shown. The
   ones that build or update an artifact are the Tech Daily views, `corporate-access`, `operating-comps`,
   `thesis-watch` and `insider-selling`. These Claude-hosted pages and their `ArtifactData` stores do not move. Publish pages to
   apps.srsinvest.com through SRS MCP `s3` instead, and keep their state in Supabase.
3. **Tool names.** Replace `mcp__Server__tool` with however the new platform names that tool. Usually that
   is the bare tool name.
4. **Paths.** Scratchpad paths, `~/.claude/...` and "load via tool_search" steps can be dropped or replaced
   with the platform's working directory.

Most skills are plain instructions (filters, formats, checklists, source routing). They work unchanged
anywhere that can reach the same data.

## Suggested first test

Run one simple, read-only skill end to end on the new platform, such as `plain-summarizer` or
`elevator-pitch` for one ticker, and compare it with Claude's output. Then run one digest in test mode,
writing to a Notion draft and not to Supabase, before scheduling anything.
