-- the themes of every node (domain, field, subfield, topic) by momentum, junk fragments removed.
-- a keyword is a theme of a node only if the node holds a real share of that keyword's papers since 2021 (8% for a topic, 15% a subfield, 25% a field, 40% a domain):
-- a method, dataset or product name used everywhere ("xgboost", "chatgpt") is a theme where it lives, not in every field that uses it.
with t as (select 't' || cast(d.k as varchar) node, d.slug, d.name, d.w21, d.w22, d.w23, d.w24, d.w25, d.w26, d.fwci, d.score, k.recent from academia.d_dir_topic d join academia.v2_kw2 k on k.slug = d.slug and not k.junk),
s as (select 's' || cast(d.k as varchar) node, d.slug, d.name, d.w21, d.w22, d.w23, d.w24, d.w25, d.w26, d.fwci, d.score, k.recent from academia.d_dir_subfield d join academia.v2_kw2 k on k.slug = d.slug and not k.junk),
sf as (select distinct 's' || cast(subfield as varchar) s, 'f' || cast(field as varchar) f, 'd' || cast(domain as varchar) d from academia.tlin),
f as (select sf.f node, s.slug, arbitrary(s.name) name, sum(w21) w21, sum(w22) w22, sum(w23) w23, sum(w24) w24, sum(w25) w25, sum(w26) w26, sum(fwci * (w24 + w25)) / nullif(sum(w24 + w25), 0) fwci, sum(score) score, arbitrary(s.recent) recent from s join sf on sf.s = s.node group by 1, 2),
dd as (select sf.d node, s.slug, arbitrary(s.name) name, sum(w21) w21, sum(w22) w22, sum(w23) w23, sum(w24) w24, sum(w25) w25, sum(w26) w26, sum(fwci * (w24 + w25)) / nullif(sum(w24 + w25), 0) fwci, sum(score) score, arbitrary(s.recent) recent from s join sf on sf.s = s.node group by 1, 2),
u as (select * from t union all select * from s union all select * from f union all select * from dd),
v as (select u.*, least(cast(w21 + w22 + w23 + w24 + w25 + w26 as double) / nullif(recent, 0), 1e0) share from u)
select * from (select *, row_number() over (partition by node order by score desc, slug) r from v where share >= (case substr(node, 1, 1) when 't' then 0.08 when 's' then 0.15 when 'f' then 0.25 else 0.40 end)) where r <= 150
