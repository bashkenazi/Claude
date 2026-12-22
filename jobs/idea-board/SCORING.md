# Evidence scoring rubric (idea board)

Scores one `research_evidence` row into `evidence_scores`. Same fields and weights as the earlier central scorer
(rubric-v2, last run 2026-11-02), so old and new scores are comparable, plus two new fields, `change_type` and
`inflection`, and a registry theme in `tags`. Used by the Nov-Dec 2026 backfill and the daily idea-board job.

Judge each row by itself, from its own text and source fields. Sign and size follow the **target company's
economics** (the `research_id` company), not the tone of the sentence.

## Fields

| Field | Values | Rule |
|---|---|---|
| `datapoint_class` | `fundamental` | Observed business evidence: results, guidance, orders, pricing, share, capacity, customer actions, channel checks, expert observations. |
| | `expectation_analyst` | A differentiated estimate or revision with a mechanism and an informed channel (e.g. "we cut 2027 EPS 8% because X"). Sell-side predictions qualify only with a material gap: roughly 300-500bp of full-year revenue growth, ~5% EPS, or a live debate flipping. |
| | `expectation_investor` | Buy-side bars, whispers, positioning. |
| | `analyst_model` | Static out-year model levels, previews of consensus, price targets without a new mechanism. |
| | `reference_series` | Industry series (WFE, HBM bits, foundry capex, TAM forecasts) with no company-specific transmission stated. |
| `tier` | 1 | Private: expert calls (Third Bridge, Tegus, AlphaSense experts), private management meetings, 1x1s, partner conversations. |
| | 2 | Public company or official: earnings calls, filings, press releases, investor days, government or regulator data. |
| | 3 | Semi-public original research: sell-side channel checks, SemiAnalysis, TrendForce, Cleveland, Edgewater, BlueFin, Counterpoint, original benchmarks. |
| | 4 | Sell-side opinion and estimates (initiations, models, target changes) without original checks. |
| | 5 | Trade-press supply-chain reports and rumours (DigiTimes, Commercial Times, Economic Daily News, The Elec), relays without a named origin, social posts. |
| `publicity` | `private` / `public` / `semi_public` | Tier 1 = private; tiers 2 and 4 = public; tier 3 = semi_public for paid research and channel checks, public for press reporting; tier 5 = public (unsourced social = semi_public). |
| `derivation` | `second_order` or null | `second_order` when the text is about another company or the industry and the effect on the target is inferred. |
| `pillar` | `growth` / `margins` / `competitive` | Growth, TAM and penetration = growth; pricing, cost, mix, gross margin = margins; share, competitors, moat = competitive. Risk rows go to the pillar they hit. |
| `magnitude` | 0 / 1 / 2 | 0 = no investment significance (restatement, capital-return context, static level, balanced mixed). 1 = incremental: confirms a trend, small effect (under ~3% of a year's revenue or EPS). 2 = material: changes the trajectory (about 5%+ of a year's revenue or EPS, a major customer won or lost, a step change in share or pricing, guidance well away from consensus, a structural shift). |
| `score` | -2..2 | sign x magnitude; sign from the target's economics. Score 0 if and only if magnitude 0. |
| `change_type` | `pricing`, `customer_win`, `customer_loss`, `share_gain`, `share_loss`, `new_product_market`, `business_model`, `supply_demand`, `financing`, `management_strategy`, or null | Only when the row shows something **new** versus before. `business_model` = how the company makes money changes (seat to consumption, hardware to software, ODM-direct, vertical integration). Null for continuations and restatements. |
| `inflection` | `accelerating`, `decelerating`, `reversal`, `none` | Change in rate or direction vs the prior period or trend stated in the row (e.g. orders +15-20% vs +30-35% before = decelerating; first decline after growth = reversal). `none` when no comparison is given. |
| `theme_key` | a key from `themes.json`, or null | Only when the row is direct evidence on one of the theme's key variables. Leave null for loose fits; most rows have no theme. |
| `customer` | name or null | The large customer when the row is about one relationship (Microsoft, OpenAI, Meta...). |
| `expected_event_date` | date or null | For `expectation_analyst` rows, the date of the event the estimate refers to. |
| `rationale` | at most 25 words | Mechanism first. |

### Tier follows the origin, not the relay

Read `primary_source` first. The broker, newsletter or tweet that passed a fact on does not set the tier.

- Management statements (calls, filings, conferences, investor days, public interviews) are tier 2, even when they reach us
  inside a broker note, newsletter or news story. A private NDR, 1x1 or partner conversation is tier 1.
- Government, regulator, grid operator, ratings agency and exchange data are tier 2.
- Original reporting by Bloomberg, Reuters, FT, WSJ, Nikkei or The Information is tier 3 (public).
- A broker's own estimate, model or view is tier 4; its channel checks are tier 3.
- Trade-press supply-chain reports, rumours and social posts are tier 5 unless they quote a named company official (then tier 2).

Calibration from the earlier scorer (Sep-Oct 2026): about 90% of `source_type = company` rows sat at tier 2 and almost none
at tier 4; magnitude averaged about 1.1. A batch that runs well above that is probably over-sizing.

### Mixed rows and deals

- `field_impact = mixed`: take the sign of the net effect on the target's earnings. Magnitude 0 only when the effects truly offset.
- M&A: the target scores the premium (20%+ = magnitude 2); the acquirer scores the deal's effect on its own growth or margins.

## Weight (computed at load, not by the scorer)

`eff_weight` = tier weight (1: 1.0, 2: 0.85, 3: 0.75, 4: 0.5, 5: 0.4) x confidence (high 1.0, medium 0.7, low 0.4, null 0.7)
x class (fundamental 1, expectation_analyst 0.5, others 0) x 0.7 if second_order; 0 when magnitude is 0.

## Loading

Scorers write to `public.evidence_scores_staging` (one row per evidence_id). `load_scores.sql` validates the values,
computes `eff_weight` and inserts into `evidence_scores` with `scorer_model = 'idea-board-scorer'`,
`scorer_version = 'rubric-v2+change-v1'`, `theme_key` stored as `tags = ['theme:<key>']`.
