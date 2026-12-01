-- dollars traced to papers that state an open problem
select m.wid, m.usd, m.awards, json_format(cast(m.funders as json)) funders, s.topic
from academia.d_money_work m join (select distinct wid from academia.gaps) g on g.wid = m.wid join academia.slim s on s.wid = m.wid
