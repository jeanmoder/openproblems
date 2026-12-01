-- how academics name their own field: keywords they entered on ORCID, the department they state, and the field of work on their Wikidata item
with s as (select orcid, lower(trim(term)) term, 'wikidata field of work' src from academia.self_wd
           union all select orcid, lower(trim(k)) term, 'orcid keyword' src from academia.orcid cross join unnest(flatten(transform(keywords, x -> regexp_split(x, '\s*[,;|/]\s*|\s+-\s+')))) t(k)
           union all select orcid, lower(trim(regexp_replace(dept, '(?i)^(department|dept\.?|school|faculty|institute|division|center|centre|college|laboratory|lab) (of|for) (the )?', ''))) term, 'orcid department' src from academia.orcid where dept is not null),
j as (select distinct s.term, s.src, p.id, p.name, p.h, p.subfield from s join academia.ref_people_o p on p.orcid = s.orcid where length(s.term) between 3 and 80 and not regexp_like(s.term, '^[0-9 .\-]+$')),
t as (select term, count(distinct id) people from j group by 1 having count(distinct id) >= 3),
sr as (select term, json_format(cast(map_agg(src, c) as json)) sources from (select term, src, count(distinct id) c from j group by 1, 2) group by 1),
sf as (select term, json_format(cast(slice(array_agg(cast(row(subfield, c) as row(s bigint, n bigint)) order by c desc), 1, 6) as json)) subfields from (select term, subfield, count(distinct id) c from j where subfield is not null group by 1, 2) group by 1),
pp as (select term, json_format(cast(slice(array_agg(cast(row(id, name, h) as row(id bigint, name varchar, h integer)) order by h desc), 1, 15) as json)) top_people from (select distinct term, id, name, h from j) group by 1)
select t.term, t.people, sr.sources, sf.subfields, pp.top_people from t join sr on sr.term = t.term left join sf on sf.term = t.term left join pp on pp.term = t.term
