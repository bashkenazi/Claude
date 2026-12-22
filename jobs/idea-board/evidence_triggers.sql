-- Idea board: evidence triggers (read-only). Returns one row per (fs, trigger, direction):
--   evidence_change  the scored-datapoint tone for a name has moved: last 30 days vs the 90 days before,
--                    or 2+ size-2 datapoints from the company or a primary source in the last 14 days
--   business_model   size-2 business changes (pricing, business model, new product/market, customer win/loss,
--                    share gain/loss) in the last 30 days, net of the other side; longs need one from tier 1-2
--   meta_numbers     META numbers callouts (our numbers vs consensus) in the last 30 days, by direction
-- combine.py merges these with build_triggers.py output and writes idea_triggers and idea_board.
-- Placeholders: {{AS_OF}} (date). The umap CTE reads idea_universe; combine.py can inline it as VALUES.
-- Scores: every rubric score in evidence_scores, plus staged idea-board scores for datapoints whose only
-- score belongs to another scorer (evidence_scores allows one score per datapoint).

with
umap(fs, t, rid) as (
  -- umap:begin
  select u.fs_id, u.ticker, r.rid
  from public.idea_universe u
  left join lateral unnest(u.research_ids) as r(rid) on true
  where u.as_of = date '{{AS_OF}}'
  -- umap:end
),
scores as (
  select s.evidence_id, s.score::numeric as score, s.magnitude::numeric as magnitude, s.tier, s.eff_weight,
         s.change_type, s.rationale
  from public.evidence_scores s
  where s.scorer_version like 'rubric%'
  union all
  select g.evidence_id, g.score, g.magnitude, g.tier,
         case when g.magnitude = 0 then 0 else
           (case g.tier when 1 then 1.0 when 2 then 0.85 when 3 then 0.75 when 4 then 0.5 else 0.4 end)
         * (case e.confidence::text when 'high' then 1.0 when 'medium' then 0.7 when 'low' then 0.4 else 0.7 end)
         * (case g.datapoint_class when 'fundamental' then 1.0 when 'expectation_analyst' then 0.5 else 0 end)
         * (case when g.derivation = 'second_order' then 0.7 else 1.0 end) end,
         g.change_type, g.rationale
  from public.evidence_scores_staging g
  join public.research_evidence e on e.id = g.evidence_id
  where not exists (select 1 from public.evidence_scores s
                    where s.evidence_id = g.evidence_id and s.scorer_version like 'rubric%')
),
ev as (
  select distinct on (u.fs, e.id)
         u.fs, e.id, e.event_date, coalesce(nullif(e.primary_source, ''), 'id ' || e.id) as src,
         s.score, s.magnitude, s.tier, s.eff_weight, s.change_type, s.rationale,
         case when e.event_date > date '{{AS_OF}}' - 30 then 'now' else 'prior' end as w
  from scores s
  join public.research_evidence e on e.id = s.evidence_id
  join umap u on u.rid = e.research_id
  where e.event_date <= date '{{AS_OF}}' and e.event_date > date '{{AS_OF}}' - 120
    and s.tier <= 3 and s.eff_weight > 0
),
tone as (
  select fs,
         sum(score * eff_weight) filter (where w = 'now') / nullif(sum(eff_weight) filter (where w = 'now'), 0) as t_now,
         sum(score * eff_weight) filter (where w = 'prior') / nullif(sum(eff_weight) filter (where w = 'prior'), 0) as t_prior,
         count(*) filter (where w = 'now') as n_now,
         count(*) filter (where w = 'prior') as n_prior,
         count(distinct src) filter (where w = 'now' and score > 0) as src_pos,
         count(distinct src) filter (where w = 'now' and score < 0) as src_neg
  from ev group by fs
),
tone_sig as (
  select fs, dir, t_now, t_prior, n_now, n_prior, d,
         case when abs(d) >= 1.2 then 3 when abs(d) >= 0.8 then 2 when abs(d) >= 0.4 then 1 else 0 end as s
  from (select t.*, t_now - coalesce(t_prior, 0) as d,
               case when t_now - coalesce(t_prior, 0) > 0 then 'long' else 'short' end as dir
        from tone t where t_now is not null) x
  where (dir = 'long' and t_now > 0 and src_pos >= 2) or (dir = 'short' and t_now < 0 and src_neg >= 2)
),
big as (
  select fs, case when score > 0 then 'long' else 'short' end as dir, count(*) as n
  from ev
  where magnitude = 2 and tier <= 2 and event_date > date '{{AS_OF}}' - 14
  group by 1, 2
  having count(*) >= 2          -- one big datapoint alone is left to business_model / earnings_change
),
evc as (
  select coalesce(t.fs, b.fs) as fs, coalesce(t.dir, b.dir) as dir,
         greatest(coalesce(t.s, 0), case when b.n >= 4 then 2 when b.n >= 2 then 1 else 0 end) as strength,
         t.t_now, t.t_prior, t.n_now, t.n_prior, t.d, coalesce(b.n, 0) as n_big
  from tone_sig t full join big b on b.fs = t.fs and b.dir = t.dir
),
top_ev as (
  select fs, case when score > 0 then 'long' else 'short' end as dir,
         jsonb_agg(jsonb_build_object('id', id, 'date', event_date, 'src', src, 'tier', tier, 'score', score,
                                      'change', change_type, 'text', left(rationale, 220))
                   order by magnitude desc, eff_weight desc, event_date desc) filter (where rk <= 3) as items
  from (select ev.*, row_number() over (partition by fs, sign(score)
                                        order by magnitude desc, eff_weight desc, event_date desc) as rk
        from ev where w = 'now' and score <> 0) z
  group by 1, 2
),
bm_g as (
  select fs, case when score > 0 then 'long' else 'short' end as dir, count(*) as n,
         count(*) filter (where tier <= 2) as n12,
         jsonb_agg(jsonb_build_object('id', id, 'date', event_date, 'src', src, 'tier', tier, 'score', score,
                                      'change', change_type, 'text', left(rationale, 220))
                   order by tier, eff_weight desc, event_date desc) as items
  from ev
  where change_type in ('business_model', 'pricing', 'new_product_market', 'customer_win', 'customer_loss',
                        'share_gain', 'share_loss')
    and magnitude = 2 and event_date > date '{{AS_OF}}' - 30
  group by 1, 2
),
bm as (
  select a.*, a.n - coalesce(b.n, 0) as netn
  from bm_g a left join bm_g b on b.fs = a.fs and b.dir <> a.dir
  -- longs need a tier 1-2 source; shorts do not, since negative changes mostly surface via channel checks (tier 3)
  where a.n - coalesce(b.n, 0) >= 1 and (a.n12 >= 1 or a.dir = 'short')
),
callouts as (
  select u.fs, case c.direction when 'positive' then 'long' else 'short' end as dir, count(*) as n,
         jsonb_agg(jsonb_build_object('id', c.id, 'date', c.created_at::date, 'text', left(c.headline, 240))
                   order by c.created_at desc) as items
  from public.meta_callouts c
  cross join lateral unnest(c.tickers) as k(tk)
  join (select distinct fs, t from umap) u on u.t = replace(k.tk, '-', ' ') or u.t = k.tk
  where c.kind = 'numbers' and c.direction in ('positive', 'negative')
    and c.created_at::date > date '{{AS_OF}}' - 30 and c.created_at::date <= date '{{AS_OF}}'
  group by 1, 2
)
select e.fs, 'evidence_change' as trigger, e.dir as direction, e.strength,
       round(e.d, 3) as value,
       jsonb_build_object(
         'tone_30d', round(e.t_now, 2), 'tone_prior_90d', round(e.t_prior, 2), 'n_30d', e.n_now,
         'n_prior', e.n_prior, 'size2_14d', e.n_big,
         'why', concat_ws('; ',
           case when e.t_now is not null then format('datapoint tone %s over 30 days vs %s the prior 90 (%s datapoints)',
             to_char(e.t_now, 'S0.00'), coalesce(to_char(e.t_prior, 'S0.00'), 'none'), e.n_now) end,
           case when e.n_big > 0 then format('%s size-2 primary datapoint(s) in 14 days', e.n_big) end),
         'items', coalesce(t.items, '[]'::jsonb)) as detail
from evc e left join top_ev t on t.fs = e.fs and t.dir = e.dir
where e.strength > 0
union all
select fs, 'business_model', dir,
       case when netn >= 4 then 3 when netn >= 2 then 2 else 1 end, netn,
       jsonb_build_object('n', n, 'net', netn, 'why', format('%s size-2 business change(s) in 30 days, %s net of the other side: %s', n, netn,
                          (select string_agg(distinct x ->> 'change', ', ') from jsonb_array_elements(items) x)),
                          'items', (select jsonb_agg(x) from (select x from jsonb_array_elements(items) x limit 3) y))
from bm
union all
select fs, 'meta_numbers', dir, least(3, case when n >= 4 then 3 when n >= 2 then 2 else 1 end), n,
       jsonb_build_object('n', n, 'why', format('%s META numbers callout(s) in 30 days', n),
                          'items', (select jsonb_agg(x) from (select x from jsonb_array_elements(items) x limit 3) y))
from callouts
order by 1, 2, 3;
