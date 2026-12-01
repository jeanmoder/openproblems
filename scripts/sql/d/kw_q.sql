-- research questions as the authors posed them: paper titles that are questions
with x as (select kw k, s.wid, s.title, s.year, s.type, s.cites, s.fwci, s.source, element_at(s.authors,1) author, s.n_authors,
        row_number() over (partition by kw order by least(coalesce(s.fwci,0),50) desc, s.cites desc) r
      from academia.slim s cross join unnest(s.kws) t(kw) where s.year >= 2022 and regexp_like(s.title, '^[A-Z].{25,}\?\s*$') and coalesce(s.fwci,0) < 200)
select x.*, rs.name source_name, p.name author_name from x left join academia.ref_sources rs on rs.id = x.source left join academia.ref_people p on p.id = x.author where r <= 12 order by k, r
