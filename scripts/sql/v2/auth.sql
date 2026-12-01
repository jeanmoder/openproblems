-- who wrote each work since 2021 as printed on the paper itself: the name, position and institutions of its first 30 authors
select s.wid, s.year,
       transform(slice(w.authorships, 1, 30), a -> cast(row(try_cast(replace(a.author.id, 'https://openalex.org/A', '') as bigint), a.author.display_name, a.author_position,
         transform(slice(a.institutions, 1, 3), i -> cast(row(try_cast(replace(i.id, 'https://openalex.org/I', '') as bigint), i.type) as row(id bigint, type varchar))))
         as row(id bigint, name varchar, pos varchar, insts array(row(id bigint, type varchar))))) authors
from academia.oa_works_auth w join academia.slim s on s.wid = try_cast(replace(w.id, 'https://openalex.org/W', '') as bigint)
where w.publication_year between 2021 and 2026 and cardinality(w.authorships) > 0
