# Idea board (Stocks filter v2)

Replaces the Stocks-tab Signal score as the way ideas surface in Bobby Tech Daily (Bobby, 2026-12-21/22). The Signal
score stays as a context column. Status (2026-12-22): **v1 built.** 7,087 Nov-Dec datapoints scored, all market and
evidence triggers built, board loaded to Supabase and shown on the Tech Daily Stocks tab (Idea board view). Daily
scheduling is not built yet.

## Why the Signal score misses (2026-12-21 review)

- 44% of its weight is the last print's surprise plus forward earnings yield; nothing measures change.
- 34% of its weight reads our research as contrarian (bullish sell-side, rising estimates and a better Risk pillar
  lower the score; more negative datapoints raise it). Walk-forward out-of-sample IC ~0.00 (store/signal_score).
- No theme, no estimate gap vs Street, no technical setup, no insider buying, no catalyst.
- META callouts are good but look inward: 29 of the top 30 since 2026-12-10 were book names; `meta_universe` and
  `meta_links` are empty.

## How ideas are ranked: Bobby's criteria are ORs, not ANDs (2026-12-22)

Any one criterion can surface a name on its own. No criterion, theme included, is required. Bobby often sees the
numbers or datapoints change first and finds the theme afterwards.

1. **Triggers.** Each one runs on the whole universe by itself, ranks names within its own distribution and gives a
   direction (long or short lean) and a strength: 1 = notable, 2 = strong, 3 = extreme (about the top or bottom 2-3%).

   | Trigger | v1 rule (as built 2026-12-22; strength 1/2/3) | Source |
   |---|---|---|
   | Evidence change | rubric-scored tone (tier 1-3, weighted by `eff_weight`) over the last 30 days vs the 90 before moves >= 0.4 / 0.8 / 1.2 with 2+ sources on that side; or 2+ / 4+ size-2 tier 1-2 datapoints in 14 days | `evidence_triggers.sql` |
   | Earnings change | latest two sales guides (quarter or year, 120 days) vs consensus >= +8 / 15 / 25% or <= -3 / -6 / -12%; last sales surprise (100 days) >= +10 / 20% or <= -2 / -5%; moves over 50% capped at 1 and marked 'check data' (M&A or definition change), over 100% ignored | `build_triggers.py` |
   | Growth accelerating / decelerating | latest reported quarter (120 days, LTM >= $400m): y/y sales growth vs the quarter before moves >= max(5pp, a quarter of the prior rate); 2 when it is the second straight quarter, an inflection (marked ⚡) or 3x the threshold. Capped at 2: one report is one input. Added 2026-12-23 | `build_triggers.py` (FactSet reported quarterly sales, local currency) |
   | Beats getting larger / smaller | latest sales surprise vs the average of the prior 2-3 quarters >= +2pp / <= -2pp (5pp big); EPS >= 7pp (20pp big), only where consensus expected a profit; +1 for a third straight quarter, a big move, or sales and EPS agreeing; capped at 2. Sales surprises over 25% and EPS over 40% are skipped as definition breaks | `build_triggers.py` (FactSet sales and EPS surprise) |
   | Estimate revisions | mean percentile of 4- and 12-week EPS and sales revisions (same fiscal year) in the top or bottom 10 / 5 / 2%; or EPS +-10% in 12 weeks while the stock lags or leads peers by 15 points | `build_triggers.py` |
   | Numbers gap | run-rate flex vs Street: last 5 quarterly sales actuals (LTM >= $400m); growth g = next-quarter USD guide vs the year-ago quarter, else last y/y; Street = NTM consensus / LTM - 1. Long: (1 + 0.75 x min(g, 100%)) / (1 + Street) - 1 >= 10 / 20 / 35%. Short: (1 + g) / (1 + Street) - 1 <= -15 / -25 / -40%. Street > +100% or g < -50% capped at 1 and marked 'revenue base in transition'; memory and storage flagged cyclical. No M&A adjustment yet | `build_triggers.py` |
   | META numbers | META `numbers` callouts in 30 days, netted across sides in `combine.py`: net 1 / 2-3 / 4+ (mostly book names) | `evidence_triggers.sql` |
   | Business change | size-2 datapoints labelled pricing, business model, new product or market, customer won or lost, share gain or loss in 30 days, net of the other side (longs need one from tier 1-2): net 1 / 2-3 / 4+ | `evidence_triggers.sql` |
   | Technical (weekly) | count of: 52-week high or low in the last 2 weeks; cross of the 40-week line on 1.3x volume; top or bottom decile 13-week return vs peers | `build_triggers.py` |
   | Insider buying | open-market buys in 90 days: CEO/CFO >= $250k (1), >= $1m (2), >= $10m or >= $1m with 3+ buyers (3); 3+ / 5+ buyers (1 / 2); >= $1m in total (1) | `build_triggers.py` |
   | Insider selling | CEO/CFO sales outside 10b5-1 plans in 90 days >= $1m / $5m; +1 when both sell | `build_triggers.py` |
   | Cheap | universe percentile of (discount to own 5-year median NTM P/E + P/E vs peers) in the bottom 10 / 5 / 2%, and in the bottom quarter of its own history | `build_triggers.py` |
   | Expensive | the same in the top 10 / 5 / 2%, and in the top quarter of its own history | `build_triggers.py` |
   | Theme | in a confirmed or open theme in `themes.json` (proposed themes are labels only); alone it gives tier C at most | `build_triggers.py` |

   Valuation and divergence are ranked against the universe and peers, not in absolute terms: after the Q4 de-rating
   (NVDA $222 to $141 in 13 weeks, 9x NTM P/E), 74 names sat in the bottom decile of their own history.

2. **Score** = strength of the strongest trigger + 0.5 for each other trigger pointing the same way. Earnings change,
   growth and beats read the same earnings report, so they count as one input: after the first, each adds 0.25. Triggers pointing
   the other way are shown as "against" chips. They do not block a name or lower its score. A name with triggers on
   both sides shows on its stronger side only (both when tied).
3. **Tiers:**
   - **A:** score >= 3.5 with at least two independent non-theme inputs agreeing, or >= 3 with three. One extreme
     trigger alone stops at B and still leads its trigger's list. (Was score >= 3 with two inputs until the growth and
     beat triggers came in on 2026-12-23: A longs went from 22 to 42 under the old rule, 30 under this one.)
   - **B:** score >= 2.
   - **C:** score >= 1.
   The board also lists the top names under each trigger, so every criterion gets airtime even when nothing else agrees.
4. **Flags, not filters** (from Bobby's triage, `idea_feedback` and `meta_pitches`). Each is shown on the idea card.
   Built in v1: late (the move already happened), oversold or overbought, small-cap short ($0.05-2.5bn US market cap,
   the SMR lesson), reports within 30 days (confirmed or projected date), cyclical P/E, theme risk, stay-away long.
   Not built yet:
   - crushed, cheap short with upside options (CRDO);
   - binary, highly levered long (CRWV);
   - overlaps the book (HPQ vs memory longs);
   - no catalyst within 2 quarters (SNDK).
   Only `store/ideas/exclude_long.json` (Bobby's explicit stay-away longs) removes a name, and only on the long side.
5. **Theme discovery.** Names that surface with no theme are grouped weekly by shared drivers, customers, suppliers
   and datapoint text. Any group of 3+ names showing the same change is proposed as a new theme for Bobby to accept
   or reject.
6. **Calibration:** thresholds and weights refit on Bobby's verdicts (pursue / watch / pass plus a reason chip: late,
   too small, too levered, overlaps book, no catalyst, no gap), not only on forward returns. The loop is in
   `FEEDBACK.md` (built 2026-12-23).

## How it runs (v1)

1. **Score new datapoints** (`SCORING.md`): scorers insert into `evidence_scores_staging`; `load_scores.sql` validates
   and loads into `evidence_scores` as `idea-board-scorer` / `rubric-v2+change-v1`. `evidence_scores` allows one score
   per datapoint, so rows another scorer owns (META thesis owner) stay in staging and the triggers read them there.
2. **Market triggers**: `build_triggers.py inputs.json --as-of D --out OUT` reads FactSet consensus, guidance,
   surprises (last quarter and the 5 quarters of actuals), NTM sales and EPS, shares outstanding, the earnings calendar,
   quarterly and weekly prices, Insider Score files, `themes.json` and `exclude_long.json` (see `inputs.example.json`).
   Writes `10_universe.sql` (`idea_universe`), `20_market_triggers.sql` (`idea_triggers`), `triggers.json`,
   `universe_out.json`.
3. **Evidence triggers**: `combine.py evidence-sql --out OUT --as-of D [--inline]` renders `evidence_triggers.sql`
   (read-only); save its rows as `OUT/evidence.json`.
4. **Board**: `combine.py board --out OUT --as-of D --book book.json --exclude-long exclude_long.json` writes
   `40_evidence_triggers.sql`, `50_board.sql` (`idea_board`), `board.md` and `rows_<table>.json`.
5. **Load**: `load_rest.py --out OUT --as-of D` (SUPABASE_URL and SUPABASE_KEY, the publishable key, from the
   environment) replaces the date's rows in `idea_triggers`, `idea_board` and `idea_universe` and checks the counts.
   The SQL files do the same through `execute_sql`.
6. (Retired 2026-12-23: the standalone "Idea board" page. The board lives only in Tech Daily.)
7. **Tech Daily** (the only view; Bobby 2026-12-23: "a separate tab ... part of the pipeline tab"): Pipeline tab ›
   Idea board, `#ideas/board` (`#stocks/~ideas` redirects there; Pipeline › Everything shows a summary card), drawn by `td/ideas/board.js` from page db `idea_board/latest`. Fetch the cited datapoints' sources into
   `OUT/sb_sources.json` (REST `research_evidence?select=id,primary_source,secondary_source,event_date,source_url`),
   run `td_doc.py OUT --as-of D` (writes `page/td/idea_board_latest.json`, must stay under 256 KiB), then
   `db_write_files` set `idea_board/latest` on Bobby Tech Daily (slug `1c5dbf57-f845-4522-a1af-9ad046ecd7b9`).
   Rows and cited datapoints carry the rg.js rating group, so ratings reach `dp_strength` and `dp_filter_feedback`
   (section "Idea board"). `td/index.html` is a local working copy of Tech Daily and is not committed.
8. **Feedback** (Bobby 2026-12-23, `FEEDBACK.md`): every row has Your take buttons (＋ Pipeline, which is ✓ Pursue and
   adds the idea to Pipeline › Pursued and the Notion Ideas Pipeline queue / 👀 Watch / ✕ Pass / ⇄ Wrong direction / 💬),
   an opened row has a note box, and the top of the board takes free-text feedback on the board (`ib-board-<time>`),
   all saved through `td/meta/ideas-fb.js`; verdicts go to page db `idea_feedback/<key>` and Supabase
   `public.idea_feedback` (source `idea-board`, `context` = the board state at that moment). `fb_sync.py` turns them
   into the Notion toggles under "Idea Board" on OpenClaw Agent Feedback and into per-trigger calibration counts.

9. **Scheduled** (Bobby approved 2026-12-23): weekdays, `REFRESH.md` reruns steps 1-7 with `refresh.py` (plans the
   FactSet and Insider Score calls, assembles `inputs.json`, extracts SQL rows, fetches sources) from `state/universe.json`
   and `state/book.json`; daily, the `FEEDBACK.md` sync writes Bobby's verdicts to Notion.

Latest run: `runs/2026-12-22_board.md` (259 names, 449 triggers, 228 board rows: A 22 long / 19 short, B 47 / 34,
C 74 / 32). Rerun 2026-12-23 with growth and beats on the 2026-12-22 data: 667 triggers, 252 rows: A 30 / 18, B 95 / 47,
C 40 / 22.

## Before it can run well

| Gap | Evidence (2026-12-21) | Fix |
|---|---|---|
| Magnitude scoring stopped | `evidence_scores`: last bulk run 2026-11-02 (external daily job, gpt-6-astra) | Done 2026-12-22: 7,087 datapoints (ids 65536-72632) scored; needs a daily scorer |
| No market-cap or earnings-date inputs | not pulled in v1 | Done 2026-12-22: small-cap short and reports-soon flags. KPI acceleration needs Visible Alpha |
| Numbers gap is a proxy | META numbers callouts cover book names only | Done 2026-12-22: run-rate flex from FactSet actuals, guides and NTM consensus. Still needs an M&A adjustment (CEG/Calpine inflates y/y) |
| 10b5-1 plan adoptions | not in the insider pull | Add Insider Score plan filings |
| Insider roles | Insider Score labels some directors as CEO (Brian Halligan at HUBS) | Check role against the latest proxy before a buy reaches tier A |
| No theme layer | `research.general_theme` empty for 794 of 1,010; `theme_tag` on ~4% of scored rows, free text | `themes.json` -> Supabase registry + company map |
| No fresh "our numbers" | SRS bull/base/bear last loaded 2026-05-11 (94 names); VA consensus snapshots end 2026-10-31 | Quick flex for Tier A/B names from FactSet consensus |
| Theme names untracked | RKLB, ASTS, PL, IRDM, KRMN, RDW, MDA, APPN, PEGA, TEP, TTEC, HO FP not in `research` | FactSet screen, 75mm USD ADV gate, then add |
| Mixed ticker formats | `000660 KS` / `000660-KS`, `285A JP` / `285A JT`, `ADBE US` | Normalise in the job (build_stocks.norm) |

## Build order

1. Scoring pass and Nov-Dec backfill: magnitude, theme tag and business-model class in one pass. This feeds two triggers.
2. One feed per trigger over the whole universe: evidence (Supabase), earnings and revisions, valuation and technicals
   (FactSet), insiders (Insider Score). Each writes its own rows, so one feed failing does not stop the others.
3. Combine -> `idea_board` table; Tech Daily Ideas view sorted by score, with trigger chips, "against" chips, flags
   and a per-trigger section; reason chips on "Your take".
4. Theme registry and company map to Supabase (a label and a trigger); weekly theme-discovery proposals; screen and
   add untracked theme names.
5. Refit on verdicts after ~4 weeks.
