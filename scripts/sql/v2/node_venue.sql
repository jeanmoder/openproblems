-- the journals and institutions of every node. bulk repositories (far more deposits than citations) sort last.
with tj as (select 't' || cast(st.topic as varchar) node, s.id, s.name, s.type, s.publisher, s.country, s.homepage, s.h, s.works, s.cites, s.is_oa, st.n,
              row_number() over (partition by st.topic order by (s.works > 10000 and s.works > 10 * s.cites), st.n desc) r from academia.ref_source_topic st join academia.ref_src_full s on s.id = st.source),
hj as (select x.node, s.id, s.name, s.type, s.publisher, s.country, s.homepage, s.h, s.works, s.cites, s.is_oa, cast(null as integer) n, row_number() over (partition by x.node order by s.h desc) r
       from academia.ref_src_full s cross join unnest(array[s.subfield, s.field, s.domain]) x(node) where x.node is not null),
j as (select node, json_format(cast(array_agg(cast(row(id, name, type, publisher, country, homepage, h, works, cites, is_oa, n) as row(id bigint, name varchar, type varchar, publisher varchar, country varchar, homepage varchar, h integer, works integer, cites integer, is_oa integer, n integer)) order by r) as json)) journals
      from (select * from tj where r <= 50 union all select * from hj where r <= 50) group by node),
ti as (select n.node, it.institution id, sum(it.n) n from academia.ref_institution_topic it join academia.tnode n on n.topic = it.topic group by 1, 2),
ui as (select node, json_format(cast(array_agg(cast(row(id, name, type, country, city, homepage, h, works, cites, n_people, n) as row(id bigint, name varchar, type varchar, country varchar, city varchar, homepage varchar, h integer, works integer, cites integer, n_people integer, n bigint)) order by r) as json)) universities
       from (select t.node, i.id, i.name, i.type, i.country, i.city, i.homepage, i.h, i.works, i.cites, i.n_people, t.n, row_number() over (partition by t.node order by (i.works > 10000 and i.works > 10 * i.cites), t.n desc) r
             from ti t join academia.ref_inst_full i on i.id = t.id) where r <= 50 group by node)
select coalesce(j.node, ui.node) node, j.journals, ui.universities from j full join ui on ui.node = j.node
