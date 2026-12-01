-- the funded projects to show under each node: running ones first, then the largest share and most recent. 60 per node, one row per project.
with g as (select n.node, t.gid, sum(t.frac) frac from academia.v2_award_topic2 t join academia.tnode n on n.topic = t.topic group by 1, 2),
r as (select g.node, w.gid, w.title, w.funder, w.funder_name, w.p_usd usd, w.scheme, w.p_start sd, w.p_end ed, w.pi, w.inst, w.inst_name, w.country, w.url, w.active, w.est, w.p_n n,
        row_number() over (partition by g.node order by w.active desc, g.frac * coalesce(w.p_usd, 0) desc, w.p_start desc nulls last) r
      from g join academia.v2_awards1 w on w.gid = g.gid where w.lead and length(w.title) >= 10)
select node, json_format(cast(array_agg(cast(row(gid, title, funder, funder_name, usd, scheme, sd, ed, pi, inst, inst_name, country, url, active, est, n)
        as row(gid bigint, title varchar, funder bigint, funder_name varchar, usd double, scheme varchar, start_date varchar, end_date varchar, pi varchar, inst bigint, inst_name varchar, country varchar, url varchar, active boolean, est boolean, n bigint)) order by r) as json)) awards
from r where r <= 60 group by node
