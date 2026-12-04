-- Latest ARR estimate per AI-native company (same rule as the Tech Daily tab):
-- SRS ARR model's latest current month where it exists, else the latest current ARR / run-rate claim
-- (ties: confidence, then source type); fallback to annualized recognized revenue. Joined to the last valuation.
create or replace view public.ai_native_arr_latest as
with c as (
  select a.*, e.company_key, e.company_name, e.category, e.is_ai_native,
         (a.source_name = 'SRS ARR model') as srs,
         case when a.metric in ('arr','run_rate') then 1 else 2 end as basis_rank,
         case a.confidence when 'high' then 3 when 'med' then 2 when 'low' then 1 else 0 end as conf_rank,
         case a.source_type when 'company' then 5 when 'analyst' then 4 when 'press' then 3 when 'broker' then 3 when 'dataset' then 2 when 'social' then 1 else 0 end as src_rank
  from public.ai_arr_claims a join public.ai_arr_entities e using (entity)
  where e.scope = 'company_total' and a.horizon = 'current' and a.annual_mid_usd_m is not null
    and a.metric in ('arr','run_rate','recognized_revenue') and a.as_of_date <= current_date
), pick as (
  select distinct on (company_key) c.*,
         bool_or(srs) over (partition by company_key) as has_srs
  from c
  order by company_key, basis_rank, srs desc, as_of_date desc, conf_rank desc, src_rank desc
)
select p.company_key, p.company_name, p.category, p.is_ai_native,
       p.annual_mid_usd_m as arr_usd_m, p.annual_low_usd_m as arr_low_usd_m, p.annual_high_usd_m as arr_high_usd_m,
       p.as_of_date, p.metric, case when p.basis_rank = 1 then 'ARR / run-rate' else 'Revenue, annualized' end as basis,
       p.source_name, p.source_type, p.source_url, p.confidence, p.claim_id,
       v.valuation_usd_bn, v.valuation_date, v.round as valuation_round, v.source_name as valuation_source,
       case when p.annual_mid_usd_m > 0 then round(v.valuation_usd_bn * 1000 / p.annual_mid_usd_m, 1) end as ev_to_arr
from pick p left join public.ai_native_valuations v using (company_key);
comment on view public.ai_native_arr_latest is 'Latest ARR estimate per company from ai_arr_claims (SRS ARR model first, else latest ARR/run-rate claim), with last valuation and EV/ARR. Growth rates live on the Tech Daily tab (jobs/ai-native-arr/build.py).';
