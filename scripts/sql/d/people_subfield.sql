with wa as (select ts.subfield k, a author, title, least(coalesce(fwci,0), 15) f, cites, kws from academia.slim s join academia.tsub ts on ts.topic = s.topic cross join unnest(authors) t(a) where year >= 2023 and n_authors <= 30 and a is not null),
pa as (select k, author, count(*) n, sum(f) imp, sum(cites) cites, max_by(title, f*1000000+cites, 3) titles from wa group by 1,2 having count(*) >= 5),
top as (select * from (select *, row_number() over (partition by k order by imp desc) r from pa) where r <= 200),
kw as (select w.k, w.author, kk, count(*) c from wa w join top t on t.k = w.k and t.author = w.author cross join unnest(w.kws) u(kk) group by 1,2,3),
ks as (select k, author, slice(array_agg(replace(kk,'-',' ') order by c desc),1,8) kws from kw group by 1,2)
select top.k, top.r, top.author id, p.name, p.inst, i.name inst_name, i.country, p.h, p.homepage, top.n recent_works, top.imp impact, top.cites recent_cites, top.titles, ks.kws
from top join academia.ref_people p on p.id = top.author left join academia.ref_inst i on i.id = p.inst left join ks on ks.k = top.k and ks.author = top.author
