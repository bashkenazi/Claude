with ids as (select va_company_id, min(bloomberg_ticker) bbg from SRS_VENDORS.FUNDAMENTALS.VISIBLE_ALPHA_METADATA_V where va_company_id in (__IDS__) group by 1),
k as (
 select m.va_company_id, m.kpi_id, m.kpi_name,
  case
   when m.common_kpis and m.kpi_name in ('Total revenue','Revenue','Net sales','Revenues','Net revenue','Sales revenue, net','Total net sales','Operating revenue','Total revenues','Sales','Net revenues','Total net revenue','Revenue, net','Net sales revenue') then 'rev'
   when m.kpi_name in ('EPS - Diluted - Operating','EPS-Diluted - Operating','EPS - Diluted - Continuing operations - Operating','EPS - Diluted','EPS-Diluted','EPS applicable to parent - Diluted','EPS applicable to common stockholders - Diluted','EPS - Diluted - Continuing operations') then 'eps'
   when m.kpi_name in ('EBITDA - Operating','EBITDA - operating','Adjusted EBITDA','EBITDA') then 'ebitda'
   when m.kpi_name in ('Free cash flow','Free cash flow (FCF)','Free Cash Flow','Free Cash flow (FCF)','Free Cash flow','Free cash flow - Analyst published','Adjusted free cash flow','Free cash flow - Company defined','Free cash flow (FCF) - Company defined','Free cash flow - Company reported') then 'fcf'
   when m.kpi_name in ('Net debt','Net Debt','Net debt/(cash)','Net debt - Analyst published') then 'nd'
  end met,
  case m.kpi_name
   when 'Total revenue' then 1 when 'Revenue' then 2 when 'Net sales' then 3 when 'Sales revenue, net' then 4 when 'Revenues' then 5 when 'Net revenue' then 6
   when 'EPS - Diluted - Operating' then 1 when 'EPS-Diluted - Operating' then 2 when 'EPS - Diluted - Continuing operations - Operating' then 3 when 'EPS applicable to parent - Diluted' then 4 when 'EPS - Diluted' then 5 when 'EPS-Diluted' then 6
   when 'EBITDA - Operating' then 1 when 'EBITDA - operating' then 2 when 'Adjusted EBITDA' then 3 when 'EBITDA' then 4
   when 'Free cash flow' then 1 when 'Free cash flow (FCF)' then 2 when 'Free Cash Flow' then 3 when 'Free Cash flow (FCF)' then 4 when 'Free Cash flow' then 5
   when 'Net debt' then 1 when 'Net Debt' then 2 when 'Net debt/(cash)' then 3
   else 9 end pr
 from SRS_VENDORS.FUNDAMENTALS.VISIBLE_ALPHA_METADATA_V m join ids using (va_company_id)
 where m.period_type='FY'
 qualify met is not null and row_number() over (partition by m.va_company_id, met order by pr, m.period_count desc) = 1),
d as (
 select k.va_company_id, k.met, k.kpi_name, v.year, v.currency, v.reported_value r, v.consensus_value c
 from k join SRS_VENDORS.FUNDAMENTALS.VISIBLE_ALPHA_KPIS_V v on v.va_company_id=k.va_company_id and v.kpi_id=k.kpi_id and v.period_type='FY' and v.year between 2023 and 2030),
fy0 as (select va_company_id, max(year) y0 from d where met='rev' and r is not null group by 1)
select i.bbg, d.met, any_value(d.kpi_name) kpi, any_value(d.currency) ccy, f.y0,
 to_varchar(max(iff(d.year=f.y0-1, coalesce(d.r,d.c),null)),'TM9') vm1,
 to_varchar(max(iff(d.year=f.y0, coalesce(d.r,d.c),null)),'TM9') v0,
 to_varchar(max(iff(d.year=f.y0+1, coalesce(d.r,d.c),null)),'TM9') v1,
 to_varchar(max(iff(d.year=f.y0+2, coalesce(d.r,d.c),null)),'TM9') v2,
 to_varchar(max(iff(d.year=f.y0+3, coalesce(d.r,d.c),null)),'TM9') v3
from d join fy0 f using (va_company_id) join ids i using (va_company_id)
group by 1,2,5 order by 1,2
