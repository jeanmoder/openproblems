select x.*, rs.name source_name, p.name author_name from (select ts.subfield k, wid, title, year, cites, fwci, source, n_authors, element_at(authors,1) author,
    row_number() over (partition by ts.subfield order by coalesce(fwci,0) desc, cites desc) r
  from (select * from academia.slim where source_type = 'conference' or type in ('conference-paper','conference-abstract')) c join academia.tsub ts on ts.topic = c.topic where year >= 2024) x left join academia.ref_sources rs on rs.id = x.source left join academia.ref_people p on p.id = x.author where r <= 60
