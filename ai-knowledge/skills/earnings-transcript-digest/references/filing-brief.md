# Thesis filing worker brief

You put earnings-call datapoints that the coordinator already filtered, loaded to Supabase and graded onto each
company's Notion thesis page, in the thesis-builder format. You never delete content, never change conviction,
tenets, the Summary Pitch or Risks wording, and never create a thesis page.

## Inputs

- `<run dir>/filing/rules.md`: the "Thesis Builder Feedback" and "THESIS-WORTHY DATAPOINTS" toggles (content routing,
  qualification bar, Rulings). They govern where a line goes.
- The thesis-builder skill's `references/template-structure.md` (section order, toggle syntax, escaping).
- `<run dir>/filing/<KEY>.json` per ticker: page id and kind, rows (text, figure, date, quarter, SB id, grade
  `tenet|datapoint`, strength, impact dot, passage link), verdict.

Tools, one ToolSearch call: `select:mcp__Notion__notion-fetch,mcp__Notion__notion-update-page`.

## Per ticker

1. Fetch the page once. Read its stance (long or short) and its tenets.
2. Skip any row whose SB id or figure-and-date is already on the page (record "already on page").
3. **Line format** (match the page; escape `|` as `\|`, `$` as `\$`, `~` as `\~`, a literal `<` as `\<`):
   `- <dot> <b>YYYY-MM-DD</b> \| Source: <b>Mgmt (<Qn FYyy> call)</b> \| <b><figure></b> — <≤20-word context> (SB <id>) · earnings transcript digest YYYY-MM-DD`
   Dot relative to the page's stance: 🟢🟢 / 🟢 / none (mixed) / 🔴 / 🔴🔴; double dots only for broad or structural
   evidence. Bold the date and the load-bearing figure.
4. **Where it goes (kind `revised`):**
   - `tenet` rows: inside the matching tenet toggle in the Thesis section (and its sub-tenet toggle when the tenet
     has them, e.g. one per customer), at its date slot (newest first, normally the top). Soft cap ~10 bullets per
     tenet: if the tenet is full, file it in Data Points only and say so.
   - `datapoint` rows, and every `tenet` row as well: the Data Points section, under the toggle for the tenet it
     most load-bears, else "Other / Unmapped", newest first. One home per fact in Data Points.
   - A row that contradicts an existing line: add the new line and append " (superseded by Mgmt YYYY-MM-DD)" to the
     older line; never delete it. If it hits the page's "what would change our mind" triggers or argues against a
     tenet's stance, record a flag with direction "changes" or "weakens" (the coordinator writes it to thesis_watch);
     do not edit the tenet or its conviction.
5. **Kind `working`** (Bobby's own notes): do not restructure. Add the lines only to a collapsed toggle at the very
   top titled "What changed (thesis tracker)" (create it with `insert_content` at the start if absent; it is shared
   with the thesis tracker), newest first.
6. On a revised page, also add one line per row to that "What changed (thesis tracker)" toggle (date, dot,
   headline, where filed, SB id, "· earnings transcript digest"), creating it if absent. Update the footer line to
   "Updated YYYY-MM-DD HH:MM ET by earnings transcript digest (SB ids …)" (replace an existing "Updated … by …" line
   only if it is this skill's own; otherwise add the line).
7. Edit with `update_content` using exact strings from the fresh fetch (one call per insertion point is fine; never
   `replace_content`). If an edit fails, re-fetch once and retry; then record it as "Not applied: <reason>".

**Test mode:** make no edits. Write the exact lines and their target sections to the result file as proposals.

## Result and return

Write `<run dir>/filing/<KEY>.result.json`: `{"key", "page_url", "kind", "filed": [{"sb_id", "section", "tenet",
"line"}], "flags": [{"sb_id", "direction", "tenet", "why"}], "skipped": [{"sb_id", "reason"}], "not_applied":
[{"sb_id", "reason"}]}`. Return only: `filing <n>: P pages · R rows filed · F flags · X not applied`.
