-- what each topic's conference papers are about: themes in 2025-26 against 2023-24, its venues, and the papers that landed. one row per topic, as JSON.
with cw as (select * from academia.slim where (source_type = 'conference' or type in ('conference-paper','conference-abstract')) and year >= 2023 and topic is not null),
kw as (select topic, json_format(cast(array_agg(cast(row(slug, replace(slug, '-', ' '), n, prev) as row(slug varchar, name varchar, n bigint, prev bigint)) order by n desc) as json)) said
       from (select topic, kw slug, count_if(year >= 2025) n, count_if(year < 2025) prev, row_number() over (partition by topic order by count_if(year >= 2025) desc) r from cw cross join unnest(kws) t(kw) group by 1, 2 having count_if(year >= 2025) >= 3) where r <= 30 group by 1),
ve as (select topic, json_format(cast(array_agg(cast(row(id, name, homepage, type, n, cites) as row(id bigint, name varchar, homepage varchar, type varchar, n bigint, cites bigint)) order by n desc) as json)) venues
       from (select c.topic, c.source id, arbitrary(rs.name) name, arbitrary(rs.homepage) homepage, arbitrary(rs.type) type, count(*) n, sum(c.cites) cites, row_number() over (partition by c.topic order by count(*) desc) r
             from cw c join academia.ref_sources rs on rs.id = c.source where rs.type <> 'repository' group by 1, 2 having count(*) >= 3) where r <= 20 group by 1),
pa as (select topic, json_format(cast(array_agg(cast(row(wid, title, year, cites, fwci, source_name, author, author_name, n_authors) as row(wid bigint, title varchar, year integer, cites integer, fwci double, source_name varchar, author bigint, author_name varchar, n_authors integer)) order by r) as json)) papers
       from (select c.topic, c.wid, c.title, c.year, c.cites, c.fwci, rs.name source_name, element_at(c.authors, 1) author, p.name author_name, c.n_authors,
                    row_number() over (partition by c.topic order by least(coalesce(c.fwci, 0), 50) desc, c.cites desc) r
             from cw c left join academia.ref_sources rs on rs.id = c.source left join academia.ref_people p on p.id = element_at(c.authors, 1) where c.year >= 2024 and coalesce(c.fwci, 0) < 200) where r <= 25 group by 1)
select coalesce(kw.topic, ve.topic, pa.topic) topic, kw.said, ve.venues, pa.papers from kw full join ve on ve.topic = kw.topic full join pa on pa.topic = coalesce(kw.topic, ve.topic)
