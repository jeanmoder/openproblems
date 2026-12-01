-- every person's current work: their latest papers and preprints since 2023 and the themes on them
with wa as (select a author, wid, title, year, type, cites, coalesce(fwci,0) f, kws from academia.slim cross join unnest(authors) t(a) where year >= 2023 and a is not null),
x as (select author, count(*) n, count_if(type = 'preprint') preprints,
        max_by(cast(row(wid, title, year, type) as row(wid bigint, title varchar, year integer, type varchar)), year * 1000 + (case when type = 'preprint' then 500 else 0 end) + least(f, 400), 8) latest from wa group by 1),
kw as (select author, kk, count(*) c from wa cross join unnest(kws) u(kk) group by 1,2),
ks as (select author, slice(array_agg(kk order by c desc), 1, 10) kws from kw group by 1)
select x.author id, x.n, x.preprints, json_format(cast(x.latest as json)) latest, json_format(cast(ks.kws as json)) kws
from x join academia.ref_people p on p.id = x.author left join ks on ks.author = x.author order by x.author
