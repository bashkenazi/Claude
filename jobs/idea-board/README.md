# Idea board (Stocks filter v2)

Replaces the Stocks-tab Signal score as the way ideas surface in Bobby Tech Daily (Bobby, 2026-12-21/22). The Signal
score stays as a context column. Status: **spec and theme registry draft; nothing built or written to Supabase yet.**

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

   | Trigger | Fires when (starting thresholds, tuned on verdicts) |
   |---|---|
   | Evidence change (Supabase) | hard-source tone, last 30 days vs prior 90, moves >= 0.4 with 2+ sources; or one top-decile-magnitude datapoint from a hard source |
   | Earnings change | guide vs consensus >= +/-5%; KPI accelerating or decelerating two quarters running; surprise far from the company's own history |
   | Estimate revisions | 4- or 12-week NTM EPS or sales revisions in the top or bottom decile; or revisions and price moving opposite ways |
   | Numbers gap | flexing the 1-2 drivers a datapoint moves puts revenue or EPS >= +/-10% from Street |
   | Business-model or narrative change | a datapoint classed as pricing-model, new market, customer won or lost, or share shift |
   | Technical | break of the 50/200-day lines on volume, new 52-week high or low, RSI extreme, relative strength vs subsector turning |
   | Insider buying | open-market buys by the CEO or CFO, or 3+ insiders buying in 90 days |
   | Insider selling | C-suite selling outside 10b5-1 plans, large share of holdings sold, plan adoptions or changes |
   | Cheap | bottom decile vs its own 5-year history and its subsector |
   | Expensive | top decile vs its own 5-year history and its subsector |
   | Theme | name sits in a registry theme with a stance (`themes.json`) |

2. **Score** = strength of the strongest trigger + 0.5 for each other trigger pointing the same way. Triggers pointing
   the other way are shown as "against" chips. They do not block a name or lower its score.
3. **Tiers:**
   - **A:** score >= 3: one extreme trigger, or a strong one with two others agreeing.
   - **B:** score >= 2.
   - **C:** score >= 1.
   The board also lists the top names under each trigger, so every criterion gets airtime even when nothing else agrees.
4. **Flags, not filters** (from Bobby's triage, `idea_feedback` and `meta_pitches`). Each is shown on the idea card:
   - squeeze-prone short around $1bn market cap (SMR);
   - crushed, cheap short with upside options (CRDO);
   - binary, highly levered long (CRWV);
   - overlaps the book (HPQ vs memory longs);
   - no catalyst within 2 quarters (SNDK);
   - late: the move or revisions already happened.
   Only `store/ideas/exclude_long.json` (Bobby's explicit stay-away longs) removes a name, and only on the long side.
5. **Theme discovery.** Names that surface with no theme are grouped weekly by shared drivers, customers, suppliers
   and datapoint text. Any group of 3+ names showing the same change is proposed as a new theme for Bobby to accept
   or reject.
6. **Calibration:** thresholds and weights refit on Bobby's verdicts (pursue / watch / pass plus a reason chip: late,
   too small, too levered, overlaps book, no catalyst, no gap), not only on forward returns.

## Before it can run well

| Gap | Evidence (2026-12-21) | Fix |
|---|---|---|
| Magnitude scoring stopped | `evidence_scores`: last bulk run 2026-11-02 (external daily job, gpt-6-astra, ~10:30 UTC, not in Supabase); 28 of 4,216 Nov and 48 of 1,949 Dec datapoints scored | Score inside this job (magnitude + controlled theme tag in one pass); backfill ~6,100 |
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
