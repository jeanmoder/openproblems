-- who funds what: every funder x topic, in declared dollars (records with an amount) and in funded projects
select w.funder fid, arbitrary(w.funder_name) funder, t.topic, sum(w.usd * t.frac) usd, count(distinct if(w.usd is not null, w.pg)) awards_usd, count(distinct w.pg) awards, count(distinct if(w.active, w.pg)) active,
       sum(if(w.ractive, w.usd * t.frac, 0)) usd_active
from academia.v2_award_topic2 t join academia.v2_awards1 w on w.pg = t.gid where w.funder is not null group by 1, 3
