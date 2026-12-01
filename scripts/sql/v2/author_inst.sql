-- where each author is now, read off their own papers instead of the source's "last known institution" (often a second, stale or merged affiliation):
-- the institution printed on most of their papers since 2024; a university is preferred when it is on at least half as many papers as the leading one.
-- also the name as printed, so authors the base people table leaves out (no "last known institution", or under three works) can still be named.
with a as (select u.id, u.name, u.insts, w.year, w.wid from academia.v2_auth w cross join unnest(w.authors) t(u) where u.id is not null),
nm as (select id, max_by(name, c) name, sum(c) n_works, max(ly) last_year, sum(c24) n_recent from (select id, name, count(*) c, max(year) ly, count_if(year >= 2024) c24 from a group by 1, 2) group by 1),
ai as (select a.id, i.id inst, arbitrary(i.type) itype, count(distinct a.wid) c, max(a.year) ly from a cross join unnest(a.insts) t(i) where a.year >= 2024 and i.id is not null group by 1, 2),
r as (select *, max(c) over (partition by id) top, count(*) over (partition by id) n_inst from ai),
pick as (select id, inst, c, n_inst, row_number() over (partition by id order by coalesce(itype = 'education', false) desc, c desc, ly desc, inst) rk from r where c >= greatest(1e0, 0.5 * top))
select nm.id, nm.name, nm.n_works, nm.n_recent, nm.last_year, p.inst, p.c inst_works, p.n_inst from nm left join pick p on p.id = nm.id and p.rk = 1
