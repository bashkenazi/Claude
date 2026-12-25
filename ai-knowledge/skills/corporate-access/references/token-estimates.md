# Token estimates per call (from the 2026-11-16 build run)

Each tool result is read into context once, and the conversation is re-read on every later turn, so these are input-token costs for the call itself; multiply the run total by ~1.3 for the model re-reading earlier results as the run goes on.

| Call | ~Tokens each |
|---|---|
| Load SKILL.md + references | 6k (once) |
| `ArtifactData list` with `out_dir` (files on disk, not in context) | 1k |
| Notion SQL query on call notes / Companies DB (≤100 rows, few columns) | 3–8k |
| Outlook folder page (8–10 emails, summaries only) | 4–6k |
| tech@ mailbox page (25 emails, summaries) | 10–12k |
| Read one email body (`read_resource`): broker invite | 2–3k |
| Read one Corpaxe digest (HTML table) | 5–7k |
| Calendar page (25 events) | 15–20k |
| WebSearch (IR contact lookup) | 2–3k |
| WebFetch of an IR page | 3–5k |
| `search_people` | 1k |
| Bash / rollup / batch write | 1–2k |

## Typical daily run
| Part | Calls | ~Tokens |
|---|---|---|
| Skill + state | load, list | 7k |
| Notion call notes (since last run) | 1 SQL | 3k |
| Analyst folders (4 × 1 page) | 4 | 20k |
| Calendar: yesterday + next 90 days | ~5 pages | 80k |
| tech@ (last 24h) | ~3 pages + ~6 bodies | 50k |
| IR contacts (25/day until filled) | ~25 searches + ~10 fetches | 100k |
| Calendar backfill block (until done) | ~4 pages | 70k |
| Correspondence backfill (15 cos, until done ~3 wks) | ~20 searches + ~6 bodies | 35k |
| Correspondence incremental (steady state) | known domains since last run | 8k |
| Communication DB (pages edited since last run) | 1 SQL + ~1–2 fetches | 5k |
| Analyst/contact emails by exact address | 2 searches × people with an address | 10–15k now, ~40–60k at 30–40 addresses |
| Conferences (tech@ invites + team requests/schedules) | 2–4 searches, ~1 body/week | 10–15k |
| Conference backfill, 1 month per run (until 18 months covered, ~16 runs) | 3–5 searches + 1–3 schedule bodies | 25–40k |
| Rollup + write + summary | | 5k |
| **Total during backfill + IR fill (first ~2–3 weeks)** | | **~430k, ×1.3 ≈ 560k** |
| **Steady state (backfill done, IR filled)** | | **~202k, ×1.3 ≈ 265k** |

The calendar re-scan is the largest steady-state cost: most events are "No Calls" blocks, internal meetings and the JPM Asia series. If cost matters, scan the forward 90 days in full once a week and only the next 14 days on other days.
