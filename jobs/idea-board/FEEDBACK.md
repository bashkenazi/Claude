# Idea board feedback loop (Bobby, 2026-12-23)

> "There should definitely be buttons where I can enter feedback, right? There's a feedback loop on this. Let's create a
> feedback section on the Notion page." (Bobby, 2026-12-23)

## Where Bobby gives feedback

| Where | What it judges | Stored in | Reaches |
|---|---|---|---|
| **Your take** buttons on every Idea board row (＋ Pipeline = ✓ Pursue / 👀 Watch / ✕ Pass / ⇄ Wrong direction / 💬 note; an opened row has an always-open note box) | the idea | page db `idea_feedback/ib-<side>-<TICKER>`; Supabase `public.idea_feedback` (source `idea-board`, `context` jsonb = as_of, tier, score, triggers, against, flags, themes at that moment), with the price that day (`px0`) | Notion "Idea Board" toggles; calibration below; ✓ Pursue also feeds the Pipeline view and queues the Notion Ideas Pipeline (`pipeline_status`) |
| ▲ Strong / ▼ Weak / ★ Most important / ✕ Not relevant / 💬 Feedback on every row, trigger line and cited datapoint (rg.js) | the evidence | `dp_strength/<id>`, `dp_filter_feedback/fb-…`, `cm-…` with section "Idea board: …" | Datapoint Filter calibration task (6:47 PM ET) → Notion "Bobby's feedback from Tech Daily" |
| Notion page OpenClaw Agent Feedback → **Idea Board** → "Idea Board — feedback" | rules in Bobby's words | Notion | read at the start of every board run |

Code: `td/ideas/board.js` v1.1 (row buttons, Your take filter, hide-passed rule) and `td/meta/ideas-fb.js` v1.1 (save,
price at triage, Supabase copy; adds `data-fs`, `data-ctx` and exposes `__IDF.save`). The take cell holds only buttons and
chips, which rg.js strips from row text, so a verdict never changes a row's rating key.

## What a verdict does now (live, in the page)

- ✕ Pass and ⇄ Wrong direction hide the idea (filter default "Hide passed (unless new)") until something new fires: a
  cited datapoint dated after the verdict, a trigger that was not in `context.tr`, or a better tier. It then shows with
  "↻ …" in the Your take cell. Ideas triaged in the current session stay visible until the page reloads.
- ✓ Pursue: Pipeline → Pursued, and `pipeline_status = pending` for the Notion Ideas Pipeline.
- 👀 Watch: stays on the board, listed under Pipeline → Watch.
- The META → Ideas "Your triage record" scorecard grades every verdict on the move since triage, in the idea's direction
  (Pursue right when > 0; Pass right when ≤ +5%; Wrong direction right when < 0).

## Sync to Notion (scheduled daily, approved by Bobby 2026-12-23)

1. Rows: Supabase project `hftouzahniiwigcchvje` (read-only):
   `select key, ticker, fs_id, direction, headline, verdict, why, triaged_at, updated_at, px0, px0_date, context from public.idea_feedback where source = 'idea-board' and (verdict is not null or coalesce(why, '') <> '') order by coalesce(triaged_at, updated_at) desc`
   (keys `ib-board-<time>` are Bobby's free-text feedback on the board itself, from the box at the top of
   Pipeline › Idea board; notes without a verdict are kept too)
   saved as `rows.json`.
2. Prices (optional): FactSet GlobalPrices last close for the `fs_id`s → `px.json` `{fs_id: price}`.
3. `python3 -I fb_sync.py rows.json --px px.json --asof D --out OUT` writes `board_notes.md`, `verdicts.md`, `calibration.md`,
   `calibration.json`.
4. Notion page OpenClaw Agent Feedback (`576c595f491082d689e581151461103e`), toggle **Idea Board**:
   - replace the body of "Bobby's verdicts from Tech Daily" (below its italic line) with `verdicts.md`;
   - replace the italic first line of "Calibration from Bobby's verdicts" and any "By trigger" / "reasons" bullets with
     `calibration.md`, keeping the standing "What a verdict does now" and "Proposed rules" bullets;
   - add each line of `board_notes.md` not already there to the end of "Idea Board — feedback" (these are Bobby's own
     words from the Tech Daily box, which says they are copied there); otherwise never edit that toggle.
5. The idea-board rows of `dp_filter_feedback` already reach Notion through the Datapoint Filter calibration task.

## Calibration (proposed; applies once Bobby approves, after 20+ verdicts)

- **Per trigger:** count ✓ + 👀 against ✕ + ⇄ across the ideas each trigger was on (`calibration.json` → `by_trigger`).
  Passed at least 2:1 over 8+ verdicts → the trigger drops one strength step in `build_triggers.py` / `combine.py`;
  pursued at least 2:1 → gains one. Never past 1 or 3.
- **Per reason:** recurring pass reasons (already known, no gap to the Street, too small, too levered, overlaps the
  book, no catalyst, late, valuation, wrong read) become flags or filters.
- **Wrong direction on 3+ ideas from one trigger:** review the trigger's sign.
- **Evidence ratings:** ▲ / ▼ / ✕ on trigger lines and datapoints adjust the evidence scoring through the Datapoint
  Filter calibration.
- Every change is written to Notion ("Calibration from Bobby's verdicts") with the counts behind it before it is applied.
