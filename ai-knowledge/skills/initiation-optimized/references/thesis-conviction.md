# Thesis and conviction (tenets, confidence stack, conviction scores)

Adapted from the thesis-builder skill so that a deep dive ends with a thesis you can act on, not only a report:
3-6 tenets, each rated 1-10 for conviction and backed by its strongest evidence, and an overall score with a range.
It is extra work on top of the deep dive. It does not narrow the deep dive: every source, worker, skill and section
still runs. The tenets organise what the deep dive found; they do not filter what it reads.

Used in Step 1 (extra corpus), Step 4 items 3b-3c (tenets, competitor pull, conviction) and Step 5 (Thesis &
conviction tab, Phase B hand-off to thesis-builder).

## 1. Extra corpus (Step 1, coordinator, same parallel block as the Notion context)

| What | How | Why |
|---|---|---|
| **Thesis page, in full** | `notion-fetch` the `[TICKER] Thesis` page and open **every nested page and toggle**: Thesis, Data Points, Earnings quarter toggles and each call's nested page with **all of its tabs** (notes, transcript, summary) | Private and IR meeting notes are the highest-weight evidence (Tier 1) |
| **Every Revised page** | `notion-search` "[TICKER] Thesis - Revised"; read every hit (undated and dated `- Revised (YYYY-MM-DD)` versions), newest first, every toggle | One source among the others (rules below). Also the fallback when toggles on the original page do not fetch |
| **Data Tracker** | `notion-fetch` page `32aa883333de8045a48bf6931a309ca9`; every row for the ticker | Tagged by stated source and date |
| **Supabase, 12 months, scored** | Resolve **every** `research_id` the company sits under, with the stored competitors, then pull 12 months (not only the 9-month window) with `evidence_scores` (SQL below). Large results spill to a file: group by `field_key` with python | Densest, most current datapoints; `score` (-2 to +2) hints the dot |
| **Thesis-builder feedback toggle** | From the feedback page already fetched in Step 0, also extract the "Thesis Builder Feedback" toggle | Its rules on tenets apply to the Thesis tab: specific, quantified tenets; every datapoint sized; bottoms-up math vs consensus 1-3 years out; one sub-toggle per customer for a customer-exposure tenet; sub-tenets newest first |

```sql
-- every research_id for the company, plus stored competitors
select d.id, d.ticker, d.company_name, d.subsector, r.competition_1, r.competition_2, r.competition_3
from research_directory d left join research r on r.id = d.id
where d.ticker ilike '%<TICKER>%' or d.company_name ilike '%<Company name>%';

-- subject company, trailing 12 months, with scores
select e.id, e.research_id, e.field_key, e.event_date, e.source_type, e.confidence,
       s.score, left(e.primary_source, 60) src, e.evidence_text
from research_evidence e left join evidence_scores s on s.evidence_id = e.id
where e.research_id = any(array[<ids>]) and e.event_date >= current_date - 365
order by e.event_date desc, e.id desc;
```

Confirm the company name on each `research_directory` hit and drop false matches; never invent an ID. These rows
also serve as the Step 4 stored-evidence check (the 9-month subset is what the filter compares against).

**The Revised pages are one source, not the frame.** They carry the same weight as any other source in the deep
dive: their datapoints go through the Datapoint Filter and are cited to their primary source (never to the Revised
page itself), and their tenets and conviction scores are a prior view to test, recorded in Our view like any earlier
SRS call. The deep dive's tenets come from all the evidence (§2). Where a Revised tenet still holds, Bobby's wording
can be kept; where the evidence now disagrees, say so and show the earlier score next to the new one in
`THESIS_CONVICTION` (e.g. "7/10 (Revised 2026-11-02: 8/10)"). Log each Revised page read in the Reading Tracker
under OUR WORK.

**Call notes are evidence when they record outside speakers.** What management, an expert or a customer said in a
meeting is a primary source (`Mgmt (IR meeting, YYYY-MM-DD)`). The team's own opinions in those notes stay out of
`DATAPOINTS` (`references/our-view.md` §1).

## 2. Tenets (Step 4 item 3b)

From all the evidence the deep dive gathered (the debate timeline, the key variables, the workers' notes, the sweep
outputs, our view and the Notion and Supabase corpus, with the Revised pages as one input among them), write
**3-6 load-bearing tenets**: the distinct claims that make the position
work if true. A tenet is a falsifiable, quantified opinion ("1.6T ramp takes LITE's DC optical share from ~25% to
35%+ by CY27"), not a topic ("optical"). A short thesis is written as short tenets.

- **If Bobby gave tenets** in his request, use his, tweaked only for precision.
- **Otherwise do not stop to ask.** The deep dive runs end to end; the tenets are listed in the report-back so Bobby
  can edit them, and an update run or thesis-builder picks up his edits.
- Every key variable should map to at least one tenet; a tenet with no key variable behind it is suspect.

## 3. Competitor pull (Step 4 item 3b, after the tenets)

The competitor set is W7's peers plus `competition_1-3` from Supabase, resolved to `research_id`s, plus any
customer or supplier a tenet turns on. When `competition` is empty, rank candidates by how many of their 12-month
rows mention the subject. Pull a tenet-aware slice, 100 rows per competitor at most:

```sql
select research_id, id, field_key, event_date, source_type, score, src, evidence_text from (
  select e.*, s.score, left(e.primary_source, 60) src,
         row_number() over (partition by e.research_id
           order by (e.evidence_text ~* '(<subject name>|<ticker>)') desc,
                    abs(s.score) desc nulls last, e.event_date desc, e.id desc) rn
  from research_evidence e left join evidence_scores s on s.evidence_id = e.id
  where e.research_id = any(array[<competitor ids>]) and e.event_date >= current_date - 365
    and (e.field_key in ('competition','tam')
         or e.evidence_text ~* '(<subject name>|<ticker>)'
         or e.evidence_text ~* any(array['<tenet keyword>', ...]))
) x where rn <= 100 order by research_id, event_date desc;
```

Tenet keywords are the 3-8 distinctive terms of the tenets. Competitor rows are read-through only (share shifts,
pricing, capacity, customer wins and losses, technology gaps) and land on the Thesis tab only when they bear on a
tenet, tagged with the competitor (`Source: Mgmt (MU Q4 call) via SB 41211`). They also feed Competition & share.
A row that reads like another company's facts is a likely mis-file: leave it out and list its `SB <id>` in the
Reading Tracker.

## 4. Evidence per tenet and the confidence stack

For each tenet take the most important supporting **and** contradicting points from everything the deep dive read
(workers' notes, sweep outputs, thesis page and call notes, Data Tracker, Supabase subject and competitor rows).
Soft cap about 10 per tenet on the Thesis tab; quantified points beat unquantified ones. The full set stays in
`DATAPOINTS` with its `Tenet` column (one home per fact: a point bearing on two tenets goes under the one it most
load-bears; `Other` when it maps to none).

| Tier | Source | Supabase `source_type` |
|---|---|---|
| **1 (highest)** | Management in **private or IR meetings** (call-note tabs) | `company` rows from an SRS or IR meeting |
| **2** | Management on **earnings calls, conferences, analyst day** | other `company` rows |
| **2 (equal)** | **Primary diligence**: expert calls, Cleveland, Edgewater, SemiAnalysis, BWG, Third Bridge | `independent_research`, `expert_call` |
| **3** | **Sell-side**, news, X, Substack, Reddit | `sell_side`, `news`, `twitter`, `substack`, `reddit` |

Tier 1 and Tier 2 carry a tenet; Tier 3 corroborates but is never the only support. When a number appears in
several tiers, cite the highest and note the corroboration. Credit the primary source, never the forwarding broker.
Keep contradicting evidence, marked with red dots: a tenet without its bear evidence is useless.

**Bullet format** (one line each, newest first within a tenet or sub-tenet):

`🟢🟢 **2026-06-24** | Source: SemiAnalysis | **AMZN incremental AEC share 70% → 50%** (F4/26 → F4/27) — [≤20-word sizing context] (SB 2988)`

Dot first (🟢🟢 / 🟢 / no dot for mixed / 🔴 / 🔴🔴); bold date and bold load-bearing figure; size every point
(customer → % of revenue; volume → base and ASP); end with `(SB <id>)` or the Quartr passage marker when there is one.

**Sub-tenets.** Split a tenet into sub-tenets when it has distinct parts: one per customer for a customer-exposure
tenet (with % of revenue in the title), otherwise one per product, fab or region.

## 5. Conviction (Step 4 item 3c)

- **Each tenet 1-10**: belief in the claim from the balance and weight of evidence under the confidence stack. A
  tenet confirmed in management meetings and corroborated by primary diligence scores higher than one resting on
  sell-side and X; contradicting evidence pulls it down. Judgment, not a formula. A tenet resting only on Tier 3
  cannot read 9/10.
- **Overall 1-10**: a weighted read, not an average; a broken load-bearing tenet drags it down. One line on how you
  got there, plus the **conditional band** ("8/10; 9 with confirmed Oracle ZFO breadth, 6 if concentration
  re-accelerates").
- **Flag high-conviction, thin-support tenets** in the report-back: that is where the book is most exposed.
- The overall conviction must agree with `RATING` and the key variables; if it does not, say why in `THESIS_OVERALL`.

## 6. Fields (Section 1b, tab `init-thesis`)

- `THESIS_PITCH`: claim-plus-math bullets organised by driver; each carries the conclusion and the arithmetic
  (TAM or units × ASP, share × TAM, valuation bridge, floor and ceiling), labelled as a derived estimate and set
  against consensus 1-3 years out. Lead with the number. The last bullet reads **Net: [stance], conviction X/10** and
  the band.
- `THESIS_OVERALL`: the overall score, band and one line of reasoning.
- `THESIS_CONVICTION` (table, header first): # | Tenet | Conviction | Support (Tier 1 / 2 / 3 counts) | What would
  break it.
- `THESIS_TENETS`: one dict per tenet: `title` (`Tenet N - [full-sentence falsifiable stance]`), `conviction`,
  `bullets`, optional `subtenets` (`title`, `bullets`) and `read`, the **Investment read**: the one-to-two-sentence
  so-what. Every tenet has one.
- `THESIS_CHANGE_MIND`: what would change our mind, tenet by tenet, each with the datapoint and when it could land.

The Primer glossary covers acronyms the Thesis tab uses; expand load-bearing ones at first use.

## 7. Phase B hand-off to thesis-builder

Launch thesis-builder (Step 5 item 4) **with the tenets and the competitor set pre-supplied** in its prompt, so it
confirms them in one line and runs without stopping, and point it at the run folder (notes, `numbers/`, the
Supabase pulls) so it does not re-read what the deep dive already read. It still writes the `[TICKER] Thesis -
Revised` Notion page beside the source page and never edits the source. With no thesis page, notion-cleaner runs as
before.
