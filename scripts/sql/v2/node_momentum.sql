select d.node, json_format(cast(array_agg(cast(row(d.slug, d.name, d.w21, d.w22, d.w23, d.w24, d.w25, d.w26, d.fwci, ks.n_prob, ks.usd_traced, ks.usd_desc, ks.usd_active)
        as row(slug varchar, name varchar, w21 bigint, w22 bigint, w23 bigint, w24 bigint, w25 bigint, w26 bigint, fwci double, n_prob bigint, usd_traced double, usd_desc double, usd_active double)) order by d.r) as json)) momentum
from (select * from academia.v2_node_dir where r <= (case when node like 't%' then 80 else 150 end)) d left join academia.v2_kw_stat ks on ks.slug = d.slug group by d.node
