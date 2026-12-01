-- what each node's conference papers are about, where, and which landed. topics have their own figures; subfields and above are rolled up.
with sf as (select distinct subfield, 's' || cast(subfield as varchar) s, 'f' || cast(field as varchar) f, 'd' || cast(domain as varchar) d from academia.tlin),
m as (select subfield, s node from sf union all select subfield, f from sf union all select subfield, d from sf),
kw as (select node, json_format(cast(array_agg(cast(row(slug, name, n, prev) as row(slug varchar, name varchar, n bigint, prev bigint)) order by n desc) as json)) said
       from (select m.node, c.slug, arbitrary(c.name) name, sum(c.n) n, sum(c.prev) prev, row_number() over (partition by m.node order by sum(c.n) desc) r
             from academia.d_conf_sub_kw c join m on m.subfield = c.k join academia.v2_kw2 k on k.slug = c.slug and not k.junk group by 1, 2) where r <= 40 group by 1),
ve as (select node, json_format(cast(array_agg(cast(row(id, name, homepage, type, n, cites) as row(id bigint, name varchar, homepage varchar, type varchar, n bigint, cites bigint)) order by n desc) as json)) venues
       from (select m.node, c.id, arbitrary(c.name) name, arbitrary(c.homepage) homepage, arbitrary(rs.type) type, sum(c.n) n, sum(c.cites) cites, row_number() over (partition by m.node order by sum(c.n) desc) r
             from academia.d_conf_subfield c join m on m.subfield = c.k join academia.ref_sources rs on rs.id = c.id where rs.type <> 'repository' group by 1, 2) where r <= 30 group by 1),
pa as (select node, json_format(cast(array_agg(cast(row(wid, title, year, cites, fwci, source_name, author, author_name, n_authors) as row(wid bigint, title varchar, year integer, cites integer, fwci double, source_name varchar, author bigint, author_name varchar, n_authors bigint)) order by r) as json)) papers
       from (select m.node, c.wid, c.title, c.year, c.cites, c.fwci, c.source_name, c.author, c.author_name, c.n_authors, row_number() over (partition by m.node order by least(coalesce(c.fwci, 0), 50) desc, c.cites desc) r
             from academia.d_conf_sub_paper c join m on m.subfield = c.k where coalesce(c.fwci, 0) < 200) where r <= 40 group by 1)
select coalesce(kw.node, ve.node, pa.node) node, kw.said, ve.venues, pa.papers from kw full join ve on ve.node = kw.node full join pa on pa.node = coalesce(kw.node, ve.node)
union all select 't' || cast(topic as varchar), said, venues, papers from academia.v2_conf_topic
