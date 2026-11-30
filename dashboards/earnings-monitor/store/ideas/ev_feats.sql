-- Evidence features for today (ev_r, ev_sell, ev_neg30, n90, n30) per FactSet id, same formulas as signal_score/panel.py ev_feats.
-- Prepend the u/r/m CTEs that map the universe to research ids (see the 2026-11-30 session: match research.ticker normalised as in build_stocks.norm, else first 10 alnum chars of company_name), replace 2026-11-30 with today, save the output as ev_feats.txt.
e as (select m.fs, e.id, e.event_date::date d, lower(coalesce(e.field_key::text,'')) k, case e.field_impact::text when 'positive' then 1 when 'negative' then -1 else 0 end s,
  case e.confidence::text when 'high' then 1.0 when 'medium' then 0.75 when 'low' then 0.5 else 0.75 end c, coalesce(e.source_type::text,'') st, coalesce(e.primary_source::text,'') p
  from public.research_evidence e join m on e.research_id=m.id where e.event_date is not null and e.event_date::date <= date '2026-11-30'),
b as (select *, (date '2026-11-30' - d) age,
  case when p ~* 'inferred|extrapolat|triangulat|speculat' then 'infer'
       when p ~* 'semianalysis|cleveland|\ybwg\y|trendforce|\yidc\y|counterpoint|gartner|expert call|third bridge|guidepoint|tegus|digitimes|sensor tower|yipit|channel check|supply chain check|distributor|bluefin|edgewater' then 'channel'
       when p ~* 'management|earnings call|transcript|\yir\y|investor day|analyst day|\ycfo\y|\yceo\y|10-k|10-q|8-k|press release|filing|guidance' or st='company' then 'mgmt'
       when st='sell_side' then 'sell' when st in ('twitter','reddit') then 'social' else 'other' end bk from e),
rr as (select *, case when bk='infer' then 0.3 when bk in ('channel','mgmt') then 1.0 when bk='sell' then 0.6
   else coalesce((select v from (values ('company',1.0),('independent_research',1.0),('sell_side',0.6),('news',0.5),('substack',0.5),('email',0.5),('evernote',0.6),('fintool',0.5),('twitter',0.3),('reddit',0.2)) x(t,v) where x.t=b.st),case when bk='social' then 0.3 else 0.5 end) end rel from b)
select string_agg(fs||'|'||coalesce(round(ev_r::numeric,4)::text,'')||'|'||coalesce(round(ev_sell::numeric,4)::text,'')||'|'||coalesce(round(ev_neg30::numeric,4)::text,'')||'|'||n90||'|'||n30, ';') from (
 select fs,
  100*coalesce(sum(s*c*rel*power(0.5,age/90.0)) filter (where k like 'risk%'),0)/(coalesce(sum(rel*power(0.5,age/90.0)) filter (where k like 'risk%'),0)+5) ev_r,
  coalesce(sum(s*c) filter (where age<=90 and bk='sell'),0)/(count(*) filter (where age<=90 and bk='sell')+3) ev_sell,
  case when count(*) filter (where age<=30)>=3 then (count(*) filter (where age<=30 and s<0))::float/count(*) filter (where age<=30) end ev_neg30,
  count(*) filter (where age<=90) n90, count(*) filter (where age<=30) n30
 from rr group by fs) q