-- one row per real microfield with everything a funder sorts by: attention (papers by year), stated problems, and money (traced through funded papers; described in awards' own text)
select k.slug, k.name, k.topic, l.subfield, l.field, l.domain, k.placed, k.share, k.specific, y.w21, y.w22, y.w23, y.w24, y.w25, y.w26, y.fwci,
       coalesce(p.n_prob, 0) n_prob, coalesce(p.n_open, 0) n_open, coalesce(p.n_desk, 0) n_desk, coalesce(p.n_funded, 0) n_funded,
       t.usd usd_traced, t.usd_problems usd_traced_p, d.usd usd_desc, d.usd_active, d.active awards_active, d.awards awards_desc, d.median_award, cast(d.median_months as double) median_months
from academia.v2_kw2 k join academia.v2_kw_year y on y.slug = k.slug left join academia.tlin l on l.topic = k.topic
left join academia.v2_kw_pstat p on p.slug = k.slug left join academia.v2_money_kw t on t.slug = k.slug left join academia.v2_kw_money d on d.slug = k.slug
where not k.junk and (coalesce(p.n_prob, 0) >= 3 or y.w24 + y.w25 >= 40)
