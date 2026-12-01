-- bucket: mod(fid, 64) 64
-- a funder's portfolio: the topics it funds (by declared dollars and by funded project), its money by year, and what it typically awards
with ft as (select fid, json_format(cast(array_agg(cast(row(topic, usd, awards, active) as row(topic integer, usd double, awards bigint, active bigint)) order by coalesce(usd, 0) desc, awards desc) as json)) topics
            from (select *, row_number() over (partition by fid order by coalesce(usd, 0) desc, awards desc) r from academia.v2_funder_topic) where r <= 40 group by 1),
fy as (select fid, json_format(cast(map_agg(cast(y as varchar), u) as json)) by_year, json_format(cast(map_agg(cast(y as varchar), c) as json)) n_by_year
       from (select w.funder fid, w.y, cast(round(coalesce(sum(w.usd), 0)) as bigint) u, count(distinct w.pg) c from academia.v2_awards1 w where w.funder is not null and w.y between 2012 and 2026 group by 1, 2) group by 1),
fs as (select w.funder fid, approx_percentile(w.p_usd, 0.5) filter (where w.lead) median_award, approx_percentile(w.p_usd, 0.9) filter (where w.lead) p90_award,
              cast(approx_percentile(w.p_months, 0.5) filter (where w.lead and w.p_months between 1 and 240) as double) median_months, sum(w.usd) usd, count(distinct if(w.usd is not null, w.pg)) awards_usd,
              count(distinct w.pg) projects, count(distinct if(w.active, w.pg)) projects_active
       from academia.v2_awards1 w where w.funder is not null group by 1)
select f.id fid, ft.topics, fy.by_year, fy.n_by_year, fs.median_award, fs.p90_award, fs.median_months, fs.usd, fs.awards_usd, fs.projects, fs.projects_active
from academia.d_funder f left join ft on ft.fid = f.id left join fy on fy.fid = f.id left join fs on fs.fid = f.id
