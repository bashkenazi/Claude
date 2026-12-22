-- Idea board: load staged evidence scores into evidence_scores.
-- Validates every staged row against SCORING.md, computes eff_weight from tier, confidence, class and derivation,
-- and inserts with scorer_model 'idea-board-scorer', scorer_version 'rubric-v2+change-v1'.
-- Idempotent. evidence_scores allows one score per evidence_id (evidence_scores_evidence_id_uniq), so rows another
-- scorer already owns (e.g. meta-thesis-owner) are skipped and stay in staging; evidence_triggers.sql reads them from there.
-- Run the CHECK query first; anything it returns is not loaded and should be re-scored.

-- CHECK: staged rows that fail validation
select g.evidence_id, g.batch, g.score, g.magnitude, g.tier, g.pillar, g.publicity, g.datapoint_class,
       g.derivation, g.change_type, g.inflection, g.theme_key
from public.evidence_scores_staging g
where not (
      g.magnitude in (0, 1, 2)
  and g.score between -2 and 2
  and abs(g.score) = g.magnitude
  and g.tier between 1 and 5
  and g.pillar in ('growth', 'margins', 'competitive')
  and g.publicity in ('public', 'semi_public', 'private')
  and g.datapoint_class in ('fundamental', 'expectation_analyst', 'expectation_investor', 'analyst_model', 'reference_series')
  and coalesce(g.derivation, 'second_order') = 'second_order'
  and coalesce(g.change_type, 'pricing') in ('pricing', 'customer_win', 'customer_loss', 'share_gain', 'share_loss',
        'new_product_market', 'business_model', 'supply_demand', 'financing', 'management_strategy')
  and g.inflection in ('accelerating', 'decelerating', 'reversal', 'none')
);

-- LOAD
insert into public.evidence_scores
  (evidence_id, scorer_model, scorer_version, score, magnitude, rationale, tags, pillar, tier, eff_weight,
   publicity, datapoint_class, expected_event_date, customer, derivation, change_type, inflection)
select g.evidence_id, 'idea-board-scorer', 'rubric-v2+change-v1', g.score, g.magnitude, g.rationale,
       case when g.theme_key is not null then array['theme:' || g.theme_key] end,
       g.pillar, g.tier,
       case when g.magnitude = 0 then 0 else round(
         (case g.tier when 1 then 1.0 when 2 then 0.85 when 3 then 0.75 when 4 then 0.5 else 0.4 end)
       * (case e.confidence::text when 'high' then 1.0 when 'medium' then 0.7 when 'low' then 0.4 else 0.7 end)
       * (case g.datapoint_class when 'fundamental' then 1.0 when 'expectation_analyst' then 0.5 else 0 end)
       * (case when g.derivation = 'second_order' then 0.7 else 1.0 end), 4) end,
       g.publicity, g.datapoint_class, g.expected_event_date, g.customer, g.derivation, g.change_type, g.inflection
from public.evidence_scores_staging g
join public.research_evidence e on e.id = g.evidence_id
where g.magnitude in (0, 1, 2)
  and g.score between -2 and 2
  and abs(g.score) = g.magnitude
  and g.tier between 1 and 5
  and g.pillar in ('growth', 'margins', 'competitive')
  and g.publicity in ('public', 'semi_public', 'private')
  and g.datapoint_class in ('fundamental', 'expectation_analyst', 'expectation_investor', 'analyst_model', 'reference_series')
  and coalesce(g.derivation, 'second_order') = 'second_order'
  and coalesce(g.change_type, 'pricing') in ('pricing', 'customer_win', 'customer_loss', 'share_gain', 'share_loss',
        'new_product_market', 'business_model', 'supply_demand', 'financing', 'management_strategy')
  and g.inflection in ('accelerating', 'decelerating', 'reversal', 'none')
on conflict do nothing;
