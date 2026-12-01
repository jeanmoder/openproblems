select x.*, p.name author_name from (select source id, year, wid, title, cites, fwci, n_authors, element_at(authors,1) author, row_number() over (partition by source, year order by cites desc, coalesce(fwci,0) desc) r
  from (select * from academia.slim where source_type = 'conference' or type in ('conference-paper','conference-abstract')) c where source is not null and year >= 2023) x left join academia.ref_people p on p.id = x.author where r <= 15
 order by id, year, r
