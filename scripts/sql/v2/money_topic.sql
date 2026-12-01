-- dollars traced to each topic through the papers awards list as funded; usd_problems is the part on papers that state an open problem
select s.topic, sum(a.usd / a.n_out) usd, sum(if(g.wid is not null, a.usd / a.n_out, 0)) usd_problems, count(distinct a.pg) awards
from academia.v2_awards1 a cross join unnest(a.outputs) t(wid) join academia.slim s on s.wid = t.wid left join (select distinct wid from academia.v2_gaps2 where not meta) g on g.wid = s.wid
where a.n_out > 0 and a.usd is not null group by 1
