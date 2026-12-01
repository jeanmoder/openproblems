-- dollars traced to a paper: each award's amount split equally over the papers it lists as funded
select wid, sum(usd / n_out) usd, count(*) awards, max_by(funder, usd / n_out, 3) funders, max_by(gid, usd / n_out, 3) top_awards
from academia.d_money_award cross join unnest(outputs) t(wid) where n_out > 0 and wid is not null group by 1
