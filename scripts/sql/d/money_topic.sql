-- dollars per topic, two ways that must not be added together: traced through funded papers, and awards the source itself filed under the topic
with o as (select s.topic, sum(a.usd / a.n_out) usd, sum(if(g.wid is not null, a.usd / a.n_out, 0)) usd_problems, count(distinct a.gid) awards
           from academia.d_money_award a cross join unnest(a.outputs) t(wid) join academia.slim s on s.wid = t.wid left join (select distinct wid from academia.gaps) g on g.wid = s.wid where a.n_out > 0 group by 1),
d as (select topic, sum(usd) usd_filed, count(*) awards_filed, approx_percentile(usd, 0.5) median_award, approx_percentile(months, 0.5) filter (where months between 1 and 240) median_months from academia.d_money_award where topic is not null group by 1)
select coalesce(o.topic, d.topic) topic, o.usd, o.usd_problems, o.awards, d.usd_filed, d.awards_filed, d.median_award, d.median_months from o full join d on d.topic = o.topic
