-- bucket: mod(crc32(to_utf8(slug)), 1024) 1024
-- one row per microfield holding its whole page: description, numbers, open problems, questions, directions, papers, people, money and the awards behind it
select k.slug, k.name, k.description, k.topic, k.placed, k.share, k.specific, y.w21, y.w22, y.w23, y.w24, y.w25, y.w26, y.fwci,
       ps.n_prob, ps.n_open, ps.n_desk, ps.n_funded, pr.problems, pt.questions, pt.dirs, pt.papers, pt.people, pt.awards,
       t.usd usd_traced, t.usd_problems usd_traced_p, t.awards awards_traced, t.median_award traced_median_award, cast(t.median_months as double) traced_median_months, t.funders traced_funders,
       d.usd usd_desc, d.awards_usd, d.awards awards_desc, d.active awards_active, d.usd_active, d.median_award, cast(d.median_months as double) median_months, d.funders, d.by_year
from academia.v2_kw2 k left join academia.v2_kw_year y on y.slug = k.slug left join academia.v2_kw_pstat ps on ps.slug = k.slug left join academia.v2_kw_problem pr on pr.slug = k.slug
left join academia.v2_kw_parts pt on pt.slug = k.slug left join academia.v2_money_kw t on t.slug = k.slug left join academia.v2_kw_money d on d.slug = k.slug
where not k.junk and (pr.slug is not null or pt.slug is not null or d.slug is not null or y.slug is not null)
