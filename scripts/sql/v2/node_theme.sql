-- open directions: each node's leading themes, each with its numbers and the six best open problems that name the theme.
-- a theme needs at least three problems from two papers in the node; of two themes sharing half their problems the smaller is dropped;
-- above the topic level at most three themes come from any one topic, so one busy corner cannot stand for the field;
-- half the places go to the themes with most momentum and half to those with most stated problems, so an old unsolved question is not crowded out by a new fashion.
with c as (select * from academia.v2_node_dir where r <= 80),
np as (select n.node, kp.slug, kp.pid, kp.wid, kp.score from academia.v2_kw_prob kp join academia.tnode n on n.topic = kp.topic join c on c.node = n.node and c.slug = kp.slug where kp.rep and kp.first),
ns as (select node, slug, count(*) n_prob from np group by 1, 2 having count(*) >= 3 and count(distinct wid) >= 2),
ov as (select a.node, a.slug x, b.slug y, count(*) sh from np a join np b on b.node = a.node and b.pid = a.pid and b.slug <> a.slug group by 1, 2, 3),
dup as (select distinct ov.node, ov.x slug from ov join ns nx on nx.node = ov.node and nx.slug = ov.x join ns ny on ny.node = ov.node and ny.slug = ov.y
        where cast(ov.sh as double) / (nx.n_prob + ny.n_prob - ov.sh) >= 0.5 and (ny.n_prob > nx.n_prob or (ny.n_prob = nx.n_prob and ny.slug < nx.slug))),
tc as (select c.node, c.slug, c.name, c.w21, c.w22, c.w24, c.w25, c.w26, c.fwci, c.share, c.r, ns.n_prob, row_number() over (partition by c.node, k.topic order by ns.n_prob desc, c.r) pt
       from c join ns on ns.node = c.node and ns.slug = c.slug join academia.v2_kw2 k on k.slug = c.slug left join dup on dup.node = c.node and dup.slug = c.slug where dup.slug is null),
th0 as (select node, slug, name, w21, w22, w24, w25, w26, fwci, share, n_prob, row_number() over (partition by node order by r) rm, row_number() over (partition by node order by n_prob desc, r) rp
        from tc where node like 't%' or pt <= 3),
th as (select *, row_number() over (partition by node order by least(rm, rp), rm) r from th0
       where rm <= (case substr(node, 1, 1) when 't' then 8 when 's' then 13 else 15 end) or rp <= (case substr(node, 1, 1) when 't' then 7 when 's' then 12 else 15 end)),
j as (select np.node, np.slug, np.pid, row_number() over (partition by np.node, np.slug order by np.score desc, np.pid) r from np join th on th.node = np.node and th.slug = np.slug),
pj as (select j.node, j.slug,
         array_agg(cast(row(p.pid, p.sentence, p.kind, p.stage, p.wt, p.desk, p.year, p.cites, p.fwci, p.title, json_parse(p.people), p.n_authors, p.usd, p.n_same)
                   as row(pid bigint, s varchar, kind varchar, stage varchar, wt varchar, desk boolean, year integer, cites integer, fwci double, title varchar, people json, n bigint, usd double, n_same bigint)) order by j.r) problems
       from j join academia.v2_problem p on p.pid = j.pid where j.r <= 6 group by 1, 2)
select th.node, json_format(cast(array_agg(cast(row(th.slug, th.name, k.description, th.w21, th.w22, th.w24, th.w25, th.w26, th.fwci, th.n_prob, ks.n_prob, ks.usd_traced, ks.usd_desc, ks.usd_active, ks.awards_active, ks.median_award, ks.median_months, th.share, pj.problems)
        as row(slug varchar, name varchar, description varchar, w21 bigint, w22 bigint, w24 bigint, w25 bigint, w26 bigint, fwci double, n_prob bigint, n_prob_all bigint, usd_traced double, usd_desc double, usd_active double, awards_active bigint, median_award double, median_months double, share double,
               problems array(row(pid bigint, s varchar, kind varchar, stage varchar, wt varchar, desk boolean, year integer, cites integer, fwci double, title varchar, people json, n bigint, usd double, n_same bigint)))) order by th.r) as json)) themes
from th left join pj on pj.node = th.node and pj.slug = th.slug left join academia.v2_kw2 k on k.slug = th.slug left join academia.v2_kw_stat ks on ks.slug = th.slug group by th.node
