# Variable log and tone table (from the retired management-prep skill)

Used by meeting-prep step 5 when Bobby names key variables or asks for management prep. Inputs: the variable list after the split into component metrics (units vs ASPs as separate variables), the transcript corpus (last 8 earnings calls plus 12 months of conferences, Quartr) and the analyst day output, each data point with its event date (`event.date` / document `date` metadata is authoritative) and event type. The variables are the spine: ignore off-list content unless it directly informs a named variable.

## Per-variable dated log

For **each variable** (after the split into component metrics), produce a chronological log (oldest → newest).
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
same events that carry the ⚡ marker in the tone table; keep the two consistent. Routine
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

## Tone-over-time table

Same direction-over-time read as the log, but as a grid: **variables = rows** (use the component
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
glyph in the cell (see the PDF rules below — use a rendering marker, not the ⚡ emoji, which renders as
a black box in reportlab). Below the table, 2–4 bullets on where tone is inflecting across the variables.

**Sparse rows are a finding.** A metric the company rarely discloses (commonly ASPs) will have many
empty/neutral cells. Leave them blank rather than inventing tone, and call the silence out in the
inflection bullets ("DUV ASPs essentially never disclosed across the window") — that absence is
itself useful prep.

If there are many events, the table gets wide; with the component split it also gets tall (4+ rows).
That's expected on landscape A4 — let it run onto a second page rather than truncating columns or
shortening the ~20–25 word notes.

---

## PDF rules (when the log and tone table are printed)

Read the pdf skill before writing any PDF code. Build with **reportlab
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
- Validate syntax (`python -c "import ast; ast.parse(open(f).read())"`), save to the working folder first,
  render pages to PNG and **visually QA every page** before copying out.
- Save as `Management_Prep_[TICKER]_[YYYY-MM-DD].pdf` in the working folder and send it with a download card.

## Notion page

A new sub-page under Anthropic Output (`2d0c595f4910838a82bf0110e2694937`) titled `Management Prep — [TICKER] — [YYYY-MM-DD]`: heading_2 for each section (per-variable log, tone table, questions), a Notion table for the tone grid, bulleted lists for the log and the questions (the questions as on the Tech Daily list, with their Said context). Share the URL in chat.

## Notes

- **Variables are the spine.** Every section is organized by the named variables and nothing else.
  If a transcript discusses something off-list, ignore it unless it directly informs a named variable.
- **No analyst day.** Note it and proceed; the 8-call + 12-month corpus still carries the log.
- **Sparse history on a variable.** If management rarely addresses a named variable, say so explicitly
  (a short log is a finding) and lean the questions toward forcing disclosure on it.
- **Quartr date mislabels.** Always trust `event.date` metadata over the summary prose.
- **Wide tone table.** Many events = many columns; that's fine on landscape A4. In Notion, a wide
  table is acceptable; do not drop columns to fit.
- **Quantitative first.** Whenever a data point has a number (units, ASP, %, $/EUR), put the number
  in the log/cell verbatim — that's what makes the prep useful in the room.


## Stocks page fields (Bobby, 2026-12-24)

When the log is written to Tech Daily (`stock_mgmt/KEY` rows: d, ev, t, v, tn, k, w, q), also write:
- `sw`: a succinct summary of the row in 12 words or fewer, numbers kept (e.g. "Server share gains continue; FY27 guide above Street"). The Management tab builds a variable x earnings-call matrix from it, colour-coded by tone, so Bobby can read across columns and see how the language changed.
- Canary questions: the Canary accounting and insider-behaviour questions sit on the Management tab in one "Canary questions" toggle. Where one bears on an existing key variable and matters, add it as a question under that variable (with the usual Said context) rather than leaving it only in the toggle.
