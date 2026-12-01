with pa as (select kw k, a author, count(*) n, sum(least(coalesce(fwci,0),15)) imp, max_by(title, least(coalesce(fwci,0),15)*1000000+cites) title
            from academia.slim cross join unnest(kws) t(kw) cross join unnest(authors) u(a) where year >= 2023 and n_authors <= 30 and a is not null group by 1,2 having count(*) >= 2),
top as (select * from (select *, row_number() over (partition by k order by imp desc) r from pa) where r <= 10)
select top.k, top.r, top.author id, p.name, p.inst, i.name inst_name, i.country, p.h, p.homepage, top.n recent_works, top.title
from top join academia.ref_people p on p.id = top.author left join academia.ref_inst i on i.id = p.inst order by top.k, top.r
