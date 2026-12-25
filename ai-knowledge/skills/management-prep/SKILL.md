---
name: "management-prep"
description: "Management meeting prep skill for Bobby Ashkenazi (SRS, semis). Given a ticker + key variables, it mines the last 8 earnings calls + 12 months of conference transcripts (Quartr) and runs the analyst-day skill to track what management has said about those variables over time, then outputs a dated log (reported vs. forward, with inflection markers), a 5-level dot tone-over-time table, and 15 questions to ask. Delivers to chat, a landscape PDF, and a Notion sub-page under Anthropic Output.\nAlways use this skill when Bobby says \"management prep\", \"run management prep on [ticker]\", \"prep me for a management meeting\", \"I have a meeting with [company] management\", \"what should I ask [company] management\", \"build me questions for [company]\", or any phrase about preparing for a management/IR meeting by reviewing what the company has said about specific variables. Also trigger when Bobby gives a ticker plus a list of variables and asks what management has said about them ahead of a meeting.\n"
compatibility: "Required: Quartr MCP (earnings + conference transcripts), Notion MCP (read standing rules + write sub-page under Anthropic Output), pdf skill (PDF output). Invokes the analyst-day skill for long-term/analyst-day commentary on the variables. web_search + web_fetch for IR/analyst-day acquisition."
---

# Management Prep

## Run cost tally (applies to every run)

Keep a running token tally from the moment this skill loads until the final output is delivered. It is an **estimate** (the chat environment exposes no token meter), so always label it "est." and never present it as exact.

- **Tool calls (N):** count every tool call: MCP tools, Outlook/Notion/Slack, search/fetch, bash, file and skill reads.
- **In:** for every tool result and every file or skill read, add its approximate size in tokens: characters ÷ 4 for prose, characters ÷ 3 for tables, JSON or number-dense output. Use any size the tool reports (bytes, characters); otherwise estimate from length.
- **Out:** add the approximate size of everything written: tool inputs (page bodies, SQL, JSON, file contents) plus chat replies.
- Round to the nearest 1k (use 0.1k under 10k).
- **Report it** in the timestamp footer and as the last line of the chat reply: `Generated YYYY-MM-DD HH:MM ET · ~XXXk tokens est. (XXXk in / XXk out · N tool calls)`. If this skill otherwise has no footer, add this line at the end of its output.
- **Multi-turn runs** (a confirm or "continue" step): carry the tally forward and report the cumulative total.
- **Sub-step runs:** if this skill is being run inside another skill, do not print a separate line; the parent skill's tally includes this work.

Prepare Bobby for a management or IR meeting. The job is to surface **everything management has
said about a specific set of variables** — across the last 8 earnings calls, the trailing 12
months of conference appearances, and the most recent analyst day — then turn that into a
dated log, a tone-over-time table, and 15 questions worth asking in the room.

This skill is variable-driven: Bobby names the variables he cares about, and the entire output
is organized around exactly those variables. Do not drift into a general company overview — the
point is depth on the named variables, not breadth.

## Conditional loading

```
EVERY CALL:   Steps 0–6 in this file
STEP 2:       invoke the analyst-day skill (/mnt/skills/user/analyst-day/SKILL.md)
STEP 5 ONLY:  /mnt/skills/public/pdf/SKILL.md  (read before writing any PDF code)
```

---

## Step 0 — Standing rules + inputs

**Part A — Standing rules.** Read the **OpenClaw Agent Feedback** page `33aa883333de817c853ef25feefea41d`
via Notion MCP `notion-fetch`: "Global Feedback to be read by every agent" and the "Management Prep Feedback" (and "Analyst Day Feedback" for the analyst-day step)
toggles. They override defaults.

**Part B — Inputs (both up front).** This skill expects two things from Bobby at invocation:
1. **Ticker / company** (resolve a bare company name to the ticker + exchange yourself, e.g. `ASML-NA`).
2. **Key variables** — the specific metrics or debates to interrogate. These are usually
   unit/ASP/mix-level (e.g. "EUV revenue, units and ASPs"; "DUV units and ASPs"), not generic
   P&L lines.

**Split each variable into its component metrics.** When a named variable bundles distinct metrics
that move and get discussed separately — most commonly **units vs. ASPs** — treat each component as
its own variable (its own log section and its own tone-table row). "EUV units and ASPs; DUV units
and ASPs" therefore becomes **four** variables: EUV units, EUV ASPs, DUV units, DUV ASPs. This
matters because units and ASPs often diverge (a unit cut explained as a productivity/ASP feature is
the classic ASML example) and because a metric the company rarely discloses — e.g. DUV ASPs — shows
up as a sparse row, which is itself a finding worth surfacing rather than burying inside a combined
cell. Keep the split to genuinely separable metrics; don't over-shatter a single coherent variable.

If Bobby gave both, proceed immediately — do not re-ask. If he gave a ticker but **no variables**,
ask once, briefly, which 2–5 variables to focus on (offer a sensible starter set from what the
company reports), then proceed. Everything downstream keys off the variable list, so it must be
pinned down before pulling transcripts.

---

## Step 1 — Pull the transcript corpus (Quartr)

Use Quartr to gather the union of:
- the **last 8 earnings calls**, AND
- **all transcripts (earnings + conference) from the trailing 12 months**.

Quartr two-step pattern:
1. `action: research` → get `group_id`.
2. `action: followup` with specific `indices` (3–4 per batch) and a structured prompt that
   **names every variable from Step 0 explicitly**, asks for per-variable commentary, and demands
   the **event date** and **event type** (earnings vs. named conference) for every data point.
   Pull anything quantitative on the variables — units, ASPs, mix %, growth rates, dollar figures —
   plus the qualitative tone/direction.

**Date authority.** The Quartr followup summary text sometimes mislabels calendar dates. The
`event.date` field in the research/followup metadata is authoritative — use it for every log
entry and column header, not the dates asserted in prose.

**Shortfall.** If Quartr returns fewer than 8 earnings calls or sparse conference coverage, use
what's available and note the gap in the output — don't fabricate.

---

## Step 2 — Run the analyst day

Invoke the **analyst-day skill** (`/mnt/skills/user/analyst-day/SKILL.md`) for this ticker. The
analyst day is where management lays out the most detailed long-term framing on these variables
(unit roadmaps, ASP trajectories, mix targets), so its content is high-value here.

Use the most recent analyst day by default. Pull the variable-relevant data points out of its
output (targets, unit/ASP roadmaps, multi-year framing) and fold them into the same per-variable
structure as the transcript corpus, tagged with the analyst-day date and `[Analyst Day]` as the
event type. If the company has no analyst day, note it and move on — the transcript corpus stands.

---

## Step 3 — Per-variable dated log (output 1)

For **each variable** (after the Step 0B split), produce a chronological log (oldest → newest).
For each event, split what management said into **two bullet types**, and emit whichever apply:

- **Reported** — what actually happened in/for the quarter just reported (actuals: units shipped or
  recognized, realized ASP, segment revenue, the period's mix). Prefix the bullet with `Reported —`.
- **Forward** — forward-looking commentary given on that same call (guidance, unit/ASP/capacity
  roadmap, next-quarter or out-year framing, raises/cuts/reiterations). Prefix with `Forward —`.

Most earnings calls produce **both** a Reported and a Forward bullet per variable. Forward-only
events (Analyst Day, most conferences) produce just a Forward bullet. If a variable wasn't
addressed at an event, emit nothing for it there. Bullet format:

`• [YYYY-MM-DD] — [Event type] — [Reported|Forward] — [<=25-word note, quantitative figure first]`

Where event type is `Earnings`, a named conference (e.g. `Morgan Stanley TMT Conf`), `AGM`, or
`Analyst Day`. Keep each bullet tight and skimmable; lead with the number when there is one.

**Mark inflections in the log.** When a bullet represents a genuine change in management's
direction on that variable versus the prior reads — a guide raised, cut, a reversal, a first hard
negative/positive step — lead that bullet with a colored inflection arrow so it pops on a skim:
- Green up arrow `<font color='#15803d'><b>&#9650;</b></font>` (▲) for a **positive** inflection
  (raise, upgrade, reversal to the upside).
- Red down arrow `<font color='#dc2626'><b>&#9660;</b></font>` (▼) for a **negative** inflection
  (cut, downgrade, reversal to the downside).
Only mark genuine inflection points, not every bullet — the signal is the *change*. These are the
same events that carry the ⚡ marker in the tone table (Step 4); keep the two consistent. Routine
reiterations and in-line actuals get no arrow.

**Example (variable: EUV units):**
```
EUV Units
• 2025-07-16 — Earnings — Reported — Q2 EUV units in line; H2 low-NA shipments all NXE:3800E.
• 2024-10-16 — Earnings — Forward — ▼ 2025 Low-NA cut to "fewer than 50" units vs prior higher framing.
• 2026-04-15 — Earnings — Forward — ▲ 2027 Low-NA raised to >=80 units (from prior framing).
• 2024-11-14 — Analyst Day — Forward — Low-NA capacity roadmap to >450 wph single-expose; High-NA HVM ~2026-27.
```

Attribution: transcript/analyst-day content is management's own words, so the source is the
company/event itself (no separate primary/secondary split needed here — that rule applies to
sell-side digests, not first-party management commentary).

---

## Step 4 — Tone-over-time table (output 2)

Same direction-over-time read as the log, but as a grid: **variables = rows** (use the Step 0B
split — e.g. EUV units / EUV ASPs / DUV units / DUV ASPs as four separate rows), **events =
columns** (oldest → newest, every header dated and typed). Each cell = a tone dot (or none) + a
**~20–25 word note that stands on its own** — enough that the cell is legible without cross-reading
the section-1 log, blending the period's actual and the forward signal into one plain-English read
(e.g. "Units cut to 'fewer than 50' for 2025 vs prior ~higher; framed as 3600D mix + productivity,
not lost demand — first clear negative step"). The table's job is the at-a-glance trajectory; the
notes make each cell self-contained rather than cryptic shorthand.

5-level scale (matches Bobby's data-tracker / initial-scan convention):

| Symbol | Meaning |
|--------|---------|
| 🟢🟢 | Very positive |
| 🟢 | Positive |
| — | Mixed / neutral (no dot) |
| 🔴 | Negative |
| 🔴🔴 | Very negative |

Score tone from management's framing of that variable on that date (direction, confidence,
beats/raises vs. cuts/hedges) — not the stock reaction. Mark a clear inflection with an inflection
glyph in the cell (see Step 6 PDF rules — use a rendering marker, not the ⚡ emoji, which renders as
a black box in reportlab). Below the table, 2–4 bullets on where tone is inflecting across the variables.

**Sparse rows are a finding.** A metric the company rarely discloses (commonly ASPs) will have many
empty/neutral cells. Leave them blank rather than inventing tone, and call the silence out in the
inflection bullets ("DUV ASPs essentially never disclosed across the window") — that absence is
itself useful prep.

If there are many events, the table gets wide; with the Step 0B split it also gets tall (4+ rows).
That's expected on landscape A4 — let it run onto a second page rather than truncating columns or
shortening the ~20–25 word notes.

---

## Step 5 — 15 questions (output 3)

Generate **exactly 15 questions** to ask management, grouped under the variables they pertain to
(distribute across the variables; don't pile all 15 on one).

**Calibrate every question to be asked out loud in ~10–20 seconds.** Not a two-second one-liner,
and not a 45-second monologue. The right shape is: a brief setup that demonstrates Bobby has done
the work (references a specific prior figure/date, or a real mechanism), then a sharp ask that
**forces management to give up information** — a number, a direction, a tradeoff, a timeline. The
setup earns credibility; the question does the extracting. If a question is all setup and no extract,
or so blunt it reveals no prep, rewrite it.

Mix two kinds:

1. **"What changed?" questions** — anchor on what management said previously (date + figure) and
   ask for the delta. Short anchor, pointed ask.
   *Example:* "On the Q4 call you put 2027 low-NA EUV units at 'at least 80.' Given how fast DRAM 1c
   migration has moved since, where would you frame that today — is 80 now a floor?"
2. **Smart / oblique questions** — a one-line setup showing you understand the mechanism, then an
   ask that gets at the variable sideways to surface something off the prepared script (unit economics,
   mix, substitution, cadence, second-order effects).
   *Example:* "As single-patterning replaces multi-patterning at the leading DRAM makers, the
   wafer-pass math changes — should we be thinking about EUV layers per wafer-start rather than
   absolute unit guidance, and how does that reframe your ASP trajectory?"

Each question must be self-contained and reference the actual figure/date where it sharpens the ask.
Avoid anything generic that any analyst could ask without having reviewed the history. The test for
a good question: a smart analyst hearing it would think Bobby clearly knows the name — *and*
management can't answer it in one word.

---

## Step 6 — Output (chat + PDF + Notion)

Deliver all three. Same section order everywhere: (1) per-variable log, (2) tone table, (3) the 15
questions.

**Chat.** Post the full content inline (log + table + questions) so Bobby can read it immediately.

**PDF.** Read `/mnt/skills/public/pdf/SKILL.md` before writing any PDF code. Build with **reportlab
Platypus, landscape A4** (the tone table is wide). Follow the hard-won rules from initial-scan:
- Build every bullet/cell as a **single-line string in an explicit list**; no implicitly-concatenated
  multi-line literals for body text.
- Inside Python literals prefer **ASCII** (`-`, `~`, `->`); for currency use `EUR`/`&euro;` in
  Paragraph markup, never a raw `€` glyph in a concatenated literal.
- Render the tone dots as colored bullets via Paragraph markup
  (`<font color='#15803d'><b>●●</b></font>` for 🟢🟢, `<font color='#dc2626'><b>●</b></font>` for 🔴, etc.);
  no Unicode sub/superscript glyphs.
- **Inflection marker.** Do NOT use the ⚡ emoji (`&#9889;`) in a cell — reportlab's base fonts lack
  it and it renders as a solid black box. Use a glyph that the base font has, colored via markup,
  e.g. an orange up-triangle `<font color='#ea580c'><b>&#9650;</b></font>` (▲), placed inline before
  the cell note. QA that it renders (this exact substitution was needed on the first build).
- Validate syntax (`python -c "import ast; ast.parse(open(f).read())"`), save to `/home/claude` first,
  render pages to PNG and **visually QA every page** before copying out.
- Save to `/mnt/user-data/outputs/Management_Prep_[TICKER]_[YYYY-MM-DD].pdf` and present it.

**Notion.** Create a **new sub-page** under the Anthropic Output parent
(`33ba883333de80a6ab40d2ed18985f31`), titled `Management Prep — [TICKER] — [YYYY-MM-DD]`. Use
heading_2 for the three section headers, a Notion table for the tone grid, and bulleted lists for
the per-variable log and the 15 questions. Share the page URL in chat.

---

## Notes & edge cases

- **Variables are the spine.** Every section is organized by the named variables and nothing else.
  If a transcript discusses something off-list, ignore it unless it directly informs a named variable.
- **No analyst day.** Note it in Step 2 and proceed; the 8-call + 12-month corpus still carries the log.
- **Sparse history on a variable.** If management rarely addresses a named variable, say so explicitly
  (a short log is a finding) and lean the questions toward forcing disclosure on it.
- **Quartr date mislabels.** Always trust `event.date` metadata over the summary prose.
- **Wide tone table.** Many events = many columns; that's fine on landscape A4. In Notion, a wide
  table is acceptable; do not drop columns to fit.
- **Quantitative first.** Whenever a data point has a number (units, ASP, %, $/EUR), put the number
  in the log/cell verbatim — that's what makes the prep useful in the room.
