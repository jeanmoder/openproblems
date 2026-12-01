-- dollars traced to each microfield: a paper's traced dollars split equally over its keywords; and what the projects behind it look like (the resource need)
with wk as (select a.pg gid, a.p_usd award_usd, a.p_months months, a.funder_name funder, a.funding_type, kw, (a.usd / a.n_out) / cardinality(s.kws) share, s.wid, (g.wid is not null) states
            from academia.v2_awards1 a cross join unnest(a.outputs) t(wid) join academia.slim s on s.wid = t.wid cross join unnest(s.kws) u(kw)
            left join (select distinct wid from academia.v2_gaps2 where not meta) g on g.wid = s.wid where a.n_out > 0 and a.usd is not null),
ak as (select kw, gid, arbitrary(award_usd) award_usd, arbitrary(months) months, arbitrary(funder) funder, arbitrary(funding_type) funding_type, sum(share) share, sum(if(states, share, 0)) share_problem, count(distinct wid) works from wk group by 1, 2)
select kw slug, sum(share) usd, sum(share_problem) usd_problems, count(*) awards, sum(works) works, approx_percentile(award_usd, 0.5) median_award, approx_percentile(months, 0.5) filter (where months between 1 and 240) median_months,
       json_format(cast(map_keys(approx_most_frequent(4, funder, 2000)) as json)) funders, json_format(cast(approx_most_frequent(3, funding_type, 200) as json)) types
from ak group by 1
