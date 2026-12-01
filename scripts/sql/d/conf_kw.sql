-- what is being presented: the most frequent keywords at each conference, per year
select * from (select source id, year, replace(kw,'-',' ') name, kw slug, count(*) n, row_number() over (partition by source, year order by count(*) desc) r
  from (select * from academia.slim where source_type = 'conference' or type in ('conference-paper','conference-abstract')) c cross join unnest(kws) t(kw) where source is not null and year >= 2023 group by 1,2,kw) where r <= 25
 order by id, year, r
