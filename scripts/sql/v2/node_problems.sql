-- the leading open problems of every node (80 for a topic, 200 above), ranked by score: one statement per paper, one per problem.
-- a field's list takes the best problem of each of its subfields, then the second of each, and so on (a domain's likewise by field), so the page shows the breadth of the field.
-- above the topic level no single corner may fill the list: 15 per topic in a subfield, 8 per topic and 40 per subfield in a field, 5 per topic and 25 per field in a domain. a topic's full list is in problem_topic.
with b as (select n.node, (case when n.node like 'f%' then p.subfield when n.node like 'd%' then l.field end) grp, p.pid, p.sentence, p.kind, p.stage, p.wt, p.desk, p.year, p.cites, p.fwci, p.title, p.people, p.n_authors, p.usd, p.topic, p.n_same, p.score,
             row_number() over (partition by n.node, p.topic order by p.score desc, p.pid) rt
           from academia.v2_problem p join academia.tnode n on n.topic = p.topic left join academia.tlin l on l.topic = p.topic where not p.meta and p.rep and p.first),
b2 as (select *, row_number() over (partition by node, grp order by score desc, pid) rg from b where node like 't%' or rt <= (case when node like 's%' then 15 when node like 'f%' then 8 else 5 end)),
r as (select *, row_number() over (partition by node order by (case when grp is not null then rg else 0 end), score desc, pid) r from b2 where grp is null or rg <= (case when node like 'f%' then 40 else 25 end))
select node, json_format(cast(array_agg(cast(row(pid, sentence, kind, stage, wt, desk, year, cites, fwci, title, json_parse(people), n_authors, usd, topic, n_same)
        as row(pid bigint, s varchar, kind varchar, stage varchar, wt varchar, desk boolean, year integer, cites integer, fwci double, title varchar, people json, n bigint, usd double, topic integer, n_same bigint)) order by r) as json)) problems
from r where r <= (case when node like 't%' then 80 else 200 end) group by node
