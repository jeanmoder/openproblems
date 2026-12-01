-- directions inside a microfield: the themes that travel with it, ranked by momentum
with a as (select x k, y slug, count_if(year=2021) w21, count_if(year=2022) w22, count_if(year=2023) w23, count_if(year=2024) w24, count_if(year=2025) w25, count_if(year=2026) w26,
             avg(fwci) filter (where year between 2022 and 2025 and fwci < 200) fwci
           from academia.slim cross join unnest(kws) t(x) cross join unnest(kws) u(y) where x <> y group by 1,2 having count_if(year >= 2024) >= 5),
s as (select *, ln(1+w24+w25) * least((w24+w25+5.0)/(w21+w22+5.0), 10) * (0.5+least(coalesce(fwci,0),5)) score from a)
select k, slug, replace(slug,'-',' ') name, w21,w22,w23,w24,w25,w26, fwci, score, r from (select *, row_number() over (partition by k order by score desc) r from s) where r <= 20 order by k, r
