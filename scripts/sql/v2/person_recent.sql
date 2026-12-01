-- every person's current work: their latest eight papers and preprints since 2023, each with the paper's own statement of what it does, and the themes across them
with wa as (select a author, s.wid, s.title, s.year, s.type, coalesce(s.fwci, 0) f, s.kws from academia.slim s cross join unnest(s.authors) t(a) where s.year >= 2023 and a is not null),
x as (select w.author, count(*) n, count_if(w.type = 'preprint') preprints,
        max_by(cast(row(w.wid, w.title, w.year, w.type, am.aim) as row(wid bigint, title varchar, year integer, type varchar, aim varchar)), w.year * 1000 + (case when w.type = 'preprint' then 500 else 0 end) + least(w.f, 400), 8) latest
      from wa w left join academia.v2_aims am on am.wid = w.wid group by 1),
kw as (select author, kk, count(*) c from wa cross join unnest(kws) u(kk) group by 1, 2),
ks as (select kw.author, slice(array_agg(replace(kw.kk, '-', ' ') order by kw.c desc), 1, 10) kws from kw join academia.v2_kw2 k2 on k2.slug = kw.kk and not k2.junk group by 1)
select x.author id, x.n, x.preprints, json_format(cast(x.latest as json)) latest, json_format(cast(ks.kws as json)) kws from x left join academia.ref_people p on p.id = x.author left join academia.v2_person_problem pp on pp.id = x.author left join ks on ks.author = x.author where p.id is not null or pp.id is not null
