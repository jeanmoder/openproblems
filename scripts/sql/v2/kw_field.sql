-- where each microfield's papers actually fall, by field. a word like "homer" names an epic poet, an energy-modelling program and a synapse protein;
-- the senses live in different fields. a paper counts toward a microfield only when its field holds at least 10% of that microfield's papers (see `near`),
-- so a minor sense with a few highly cited papers cannot take over the page.
select slug, field, n, cast(n as double) / tot share, rk, (cast(n as double) / tot >= 0.10) near
from (select kw slug, l.field, count(*) n, sum(count(*)) over (partition by kw) tot, row_number() over (partition by kw order by count(*) desc) rk
      from academia.slim s cross join unnest(s.kws) t(kw) join academia.tlin l on l.topic = s.topic group by 1, 2)
