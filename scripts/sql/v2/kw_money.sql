-- the funding picture of each microfield: declared dollars of funded projects whose own text names it (split equally over the microfields a project names).
-- dollars are summed record by record; awards are counted and described per project (see awards1).
with s as (select k.slug, w.pg, w.lead, w.usd, w.usd / k.m share, w.p_usd, w.p_months months, w.funder fid, w.funder_name funder, w.funding_type ftype, w.y, w.active, w.ractive
           from academia.v2_award_kw k join academia.v2_awards1 w on w.pg = k.gid),
fl as (select slug, json_format(cast(array_agg(cast(row(fid, funder, u, n) as row(id bigint, name varchar, usd double, awards bigint)) order by u desc) as json)) funders
       from (select slug, fid, arbitrary(funder) funder, round(sum(share)) u, count(distinct pg) n, row_number() over (partition by slug order by sum(share) desc) r from s where usd is not null and funder is not null group by 1, 2) where r <= 6 group by 1),
yr as (select slug, json_format(cast(map_agg(cast(y as varchar), u) as json)) by_year from (select slug, y, cast(round(sum(share)) as bigint) u from s where y between 2012 and 2026 and usd is not null group by 1, 2) group by 1)
select a.*, fl.funders, yr.by_year from (
  select slug, sum(share) usd, count(distinct if(usd is not null, pg)) awards_usd, count(distinct pg) awards, count(distinct if(active, pg)) active, sum(if(ractive, share, 0)) usd_active,
         approx_percentile(p_usd, 0.5) filter (where lead) median_award, approx_percentile(months, 0.5) filter (where lead and months between 1 and 240) median_months from s group by 1) a
left join fl on fl.slug = a.slug left join yr on yr.slug = a.slug
