-- the funding picture of every node, from funded projects whose own text (or filing) places them in it. a project counts once per node, by the share of it that falls there.
-- dollars are summed record by record (yearly tranches add up to the project); awards are counted per project; copies under a second funder are already gone (awards1).
with s as (select n.node, t.gid, t.frac from academia.v2_award_topic2 t join academia.tnode n on n.topic = t.topic),
g0 as (select node, gid, sum(frac) frac from s group by 1, 2),
g as (select g0.node, w.pg, w.lead, w.usd, w.usd * g0.frac share, w.p_usd, w.p_months months, w.funding_type ftype, w.y, w.active, w.ractive, w.funder fid, w.funder_name
      from g0 join academia.v2_awards1 w on w.pg = g0.gid),
yr as (select node, json_format(cast(map_agg(cast(y as varchar), u) as json)) by_year, json_format(cast(map_agg(cast(y as varchar), c) as json)) n_by_year
       from (select node, y, cast(round(coalesce(sum(share), 0)) as bigint) u, count(distinct pg) c from g where y between 2012 and 2026 group by 1, 2) group by 1),
ty as (select node, json_format(cast(map_agg(ftype, c) as json)) types from (select node, ftype, count(distinct pg) c, row_number() over (partition by node order by count(distinct pg) desc) r from g where ftype is not null and ftype <> '' group by 1, 2) where r <= 6 group by 1),
fl as (select node, json_format(cast(array_agg(cast(row(fid, funder_name, u, c, a) as row(id bigint, name varchar, usd double, awards bigint, active bigint)) order by u desc, c desc) as json)) funders
       from (select node, fid, arbitrary(funder_name) funder_name, round(coalesce(sum(share), 0)) u, count(distinct pg) c, count(distinct if(active, pg)) a, row_number() over (partition by node order by coalesce(sum(share), 0) desc, count(distinct pg) desc) r from g where fid is not null group by 1, 2) where r <= 20 group by 1)
select a.*, yr.by_year, yr.n_by_year, ty.types, fl.funders from (
  select node, sum(share) usd, count(distinct if(usd is not null, pg)) awards_usd, count(distinct pg) awards, count(distinct if(active, pg)) active, sum(if(ractive, share, 0)) usd_active,
         approx_percentile(p_usd, 0.5) filter (where lead) median_award, approx_percentile(p_usd, 0.9) filter (where lead) p90_award, cast(approx_percentile(months, 0.5) filter (where lead and months between 1 and 240) as double) median_months from g group by 1) a
left join yr on yr.node = a.node left join ty on ty.node = a.node left join fl on fl.node = a.node
