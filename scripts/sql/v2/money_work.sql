-- dollars traced to a paper: each award record's amount split equally over the papers it lists as funded (copies and repeats already removed in awards1)
select wid, sum(usd / n_out) usd, count(distinct pg) awards, slice(array_distinct(max_by(funder_name, usd / n_out, 6)), 1, 3) funders, slice(array_distinct(max_by(pg, usd / n_out, 6)), 1, 3) top_awards
from academia.v2_awards1 cross join unnest(outputs) t(wid) where usd is not null and n_out > 0 and wid is not null group by 1
