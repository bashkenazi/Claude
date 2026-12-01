with x as (
 select e.id, e.created_at, r.ticker, r.general_theme th, e.field_impact imp, e.confidence::text conf, e.source_type::text st, e.primary_source ps, e.secondary_source ss, e.event_date, e.evidence_text ev
 from public.research_evidence e left join public.research r on r.id=e.research_id
 where e.created_at > now() - interval '30 days'),
y as (select *, case
 when ev ~* '(export control|\mBIS\M|entity.list|remote.access|smuggl|MATCH Act|diversion|re-export)' then 'policy'
 when ev ~* '(rental|GPU-h|/hr\M|per GPU|spot (price|index)|on-demand index|Ornn|Silicon Data)' then 'pricing'
 when ev ~* '(\mloan|bond|\mCDS|financing|SOFR|credit spread|\mdebt\M|\mSPV|private credit|backstop|DDTL)' and (th ilike '%AI%' or ticker ~ '^(CRWV|NBIS|IREN|ORCL|WULF|CIFR|APLD|GLXY|NVDA|SPCX|INDUSTRY)') then 'finance'
 when ev ~* '(token|\mARR\M|run.rate|OpenRouter|API pric|inference demand|tokens)' and (th ilike '%AI%' or ticker ~ '^(GOOGL|MSFT|AMZN|META|ANTH|OPENAI|ORCL|INDUSTRY)') then 'demand'
 when ev ~* '(\d\s?[MG]W\M|data.?cent|moratorium|permit|interconnect|\mPJM|ERCOT|campus|large.load)' and (th ilike '%AI%' or th ilike '%power%' or ticker ~ '^(INDUSTRY|GEV|VRT|ETN|BE|CEG|VST|TLN|CMI|FPS|OKLO)') then 'build'
 when th in ('AI Infrastructure','Supply-Constrained Components','AI infrastructure supply chain') or ev ~* '(\mHBM|DRAM|NAND|\mWFE|wafer|substrate|MLCC|transceiver|\mTPU|\mGPU|\mASIC|CoWoS|optical)' then 'supply'
 end area from x)
select id, to_char(created_at at time zone 'UTC','YYYY-MM-DD"T"HH24:MI') t, ticker tk, area a, imp, conf, st, left(ps,140) ps, left(ss,140) ss, event_date ed, left(ev,520) ev
from y where area is not null order by id desc limit 800 offset :offset;
