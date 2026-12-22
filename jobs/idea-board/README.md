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

## How ideas are ranked

1. **Gate: is something changing now?** Any of:
   - hard-source evidence tone (management, filings, channel checks, independent research), last 30 days vs the prior
     90, weighted by magnitude, from 2+ independent sources;
   - guidance or KPI acceleration at the latest print (`guidance_history`, `earnings_metrics`);
   - a business-model change (pricing, share shift, customer won or lost).
   No change = not an idea.
2. **Lenses** (each -2..+2, signed for the idea's direction):
   proof from earnings · theme fit (`themes.json`, Bobby's stance) · numbers gap vs Street (flex the 1-2 drivers the
   datapoint moves, `research.growth_driver_*`) · priced in? (move since the change began, revisions already made,
   rating skew, crowding; explicit **late** flag) · valuation on our EPS vs Street EPS · technicals (50/200d, RS vs
   subsector, RSI, 52w, crowding, short interest) · insiders (open-market and C-suite buys +, non-plan selling and
   10b5-1 changes -).
3. **Bobby's filters** (from his triage, `idea_feedback` and `meta_pitches`):
   - no ~$1bn squeeze-prone shorts (SMR);
   - care shorting crushed, cheap names with upside options (CRDO);
   - no binary, highly levered longs (CRWV);
   - red-flag list (`store/ideas/exclude_long.json`);
   - flag overlap with the book (HPQ vs memory longs);
   - catalyst within 2 quarters (SNDK).
4. **Tiers:**
   - **A, work it now:** change, >=10% gap vs Street, not priced, catalyst, passes filters.
   - **B, building:** change confirmed, gap not sized.
   - **C, watch:** one source, or already priced.
   - **Late:** shown, not chased.
5. **Calibration:** weights refit on Bobby's verdicts (pursue / watch / pass plus a reason chip: late, too small,
   too levered, overlaps book, no catalyst, no gap), not only on forward returns.

## Before it can run well

| Gap | Evidence (2026-12-21) | Fix |
|---|---|---|
| Magnitude scoring stopped | `evidence_scores`: last bulk run 2026-11-02 (external daily job, gpt-6-astra, ~10:30 UTC, not in Supabase); 28 of 4,216 Nov and 48 of 1,949 Dec datapoints scored | Score inside this job (magnitude + controlled theme tag in one pass); backfill ~6,100 |
| No theme layer | `research.general_theme` empty for 794 of 1,010; `theme_tag` on ~4% of scored rows, free text | `themes.json` -> Supabase registry + company map |
| No fresh "our numbers" | SRS bull/base/bear last loaded 2026-05-11 (94 names); VA consensus snapshots end 2026-10-31 | Quick flex for Tier A/B names from FactSet consensus |
| Theme names untracked | RKLB, ASTS, PL, IRDM, KRMN, RDW, MDA, APPN, PEGA, TEP, TTEC, HO FP not in `research` | FactSet screen, 75mm USD ADV gate, then add |
| Mixed ticker formats | `000660 KS` / `000660-KS`, `285A JP` / `285A JT`, `ADBE US` | Normalise in the job (build_stocks.norm) |

## Build order

1. Theme registry and company map to Supabase; screen and add untracked theme names.
2. Scoring pass and Nov-Dec backfill.
3. Daily gate + weekly lenses -> `idea_board` table; Tech Daily Ideas view grouped by theme, with reason chips on
   "Your take".
4. Per-theme tracker: key-variable readings, evidence flow, basket performance (is it priced).
5. Refit on verdicts after ~4 weeks.
