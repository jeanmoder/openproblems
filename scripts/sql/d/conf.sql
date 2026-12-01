-- conferences: every venue with conference papers since 2021
select c.source id, arbitrary(rs.name) name, arbitrary(rs.homepage) homepage, count(*) works, sum(cites) cites,
       count_if(year=2021) w21, count_if(year=2022) w22, count_if(year=2023) w23, count_if(year=2024) w24, count_if(year=2025) w25, count_if(year=2026) w26,
       arbitrary(ts.subfield) subfield
from (select * from academia.slim where source_type = 'conference' or type in ('conference-paper','conference-abstract')) c join academia.ref_sources rs on rs.id = c.source left join academia.tsub ts on ts.topic = c.topic group by 1 having count(*) >= 20
