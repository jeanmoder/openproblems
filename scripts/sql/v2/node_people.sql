-- who is active in every node now, with what they work on, how many open problems carry their name there, and whether there is a way to reach them.
-- name and institution are read off their own recent papers (author_inst); the order is impact, lifted for people who have stated open problems in the node.
with sf as (select distinct 's' || cast(subfield as varchar) s, 'f' || cast(field as varchar) f, 'd' || cast(domain as varchar) d from academia.tlin),
base as (select node, id, recent_works, impact, titles, kws from academia.v2_people2 where (node like 't%' and r <= 60) or (node like 's%' and r <= 120)),
up as (select node, id, recent_works, impact, titles, kws from (
         select m.node, p.id, p.recent_works, p.impact, p.titles, p.kws, row_number() over (partition by m.node, p.id order by p.impact desc) one
         from academia.v2_people2 p join (select s, f node from sf union all select s, d from sf) m on m.s = p.node) where one = 1),
allp as (select * from base union all select node, id, recent_works, impact, titles, kws from (select *, row_number() over (partition by node order by impact desc, id) r from up) where r <= 120),
np as (select n.node, a id, count(*) n_prob from academia.v2_problem p join academia.slim s on s.wid = p.wid join academia.tnode n on n.topic = p.topic cross join unnest(s.authors) t(a) where not p.meta and p.rep group by 1, 2)
select a.node, json_format(cast(array_agg(cast(row(a.id, coalesce(ai.name, p.name), coalesce(ai.inst, p.inst), i.name, i.country, p.h, c.homepage, c.stage, c.dept, (c.email is not null), a.recent_works, coalesce(np.n_prob, 0), a.kws, a.titles)
        as row(id bigint, name varchar, inst bigint, inst_name varchar, country varchar, h integer, homepage varchar, stage varchar, dept varchar, mail boolean, n bigint, n_prob bigint, kws array(varchar), titles array(varchar)))
        order by a.impact * (1 + 0.3 * least(coalesce(np.n_prob, 0), 5)) desc) as json)) people
from allp a left join academia.ref_people_all p on p.id = a.id left join academia.v2_author_inst ai on ai.id = a.id left join academia.ref_inst i on i.id = coalesce(ai.inst, p.inst)
     left join academia.v2_person_contact c on c.id = a.id left join np on np.node = a.node and np.id = a.id
where coalesce(ai.name, p.name) is not null group by a.node
