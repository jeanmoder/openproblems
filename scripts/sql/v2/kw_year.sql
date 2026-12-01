select kw slug, count_if(year=2021) w21, count_if(year=2022) w22, count_if(year=2023) w23, count_if(year=2024) w24, count_if(year=2025) w25, count_if(year=2026) w26,
       avg(fwci) filter (where year between 2022 and 2025 and fwci < 200) fwci, sum(cites) cites
from academia.slim cross join unnest(kws) t(kw) group by 1
