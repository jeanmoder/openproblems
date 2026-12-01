-- the awards behind each microfield, largest share first
with wk as (select a.gid, kw, (a.usd / a.n_out) / cardinality(s.kws) share from academia.d_money_award a cross join unnest(a.outputs) t(wid) join academia.slim s on s.wid = t.wid cross join unnest(s.kws) u(kw) where a.n_out > 0),
ak as (select kw k, gid, sum(share) share from wk group by 1, 2),
top as (select * from (select *, row_number() over (partition by k order by share desc) r from ak) where r <= 8)
select top.k, top.r, top.share, m.usd, m.months, w.gid, w.title, w.funder, w.funder_name, w.scheme, w.start_date, w.end_date, w.pi, w.inst, w.inst_name, w.country, w.url
from top join academia.d_money_award m on m.gid = top.gid join academia.awards w on w.gid = top.gid order by top.k, top.r
