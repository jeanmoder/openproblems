select * from (select *, row_number() over (partition by k order by n desc) r from (
  select ts.subfield k, replace(kw,'-',' ') name, kw slug, count_if(year >= 2025) n, count_if(year between 2023 and 2024) prev
  from (select * from academia.slim where source_type = 'conference' or type in ('conference-paper','conference-abstract')) c join academia.tsub ts on ts.topic = c.topic cross join unnest(kws) t(kw) where year >= 2023 group by 1,kw having count_if(year >= 2025) >= 5)) where r <= 40
