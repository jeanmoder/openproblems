-- the open problems each person has put their name to: statements on papers they authored, best first. every author is covered, also those the base people table leaves out.
select a id, count(*) n_prob, json_format(cast(max_by(cast(row(p.pid, p.sentence, p.kind, p.stage, p.year, p.title) as row(pid bigint, s varchar, kind varchar, stage varchar, year integer, title varchar)), p.score, 8) as json)) problems
from academia.v2_problem p join academia.slim s on s.wid = p.wid cross join unnest(s.authors) t(a) where not p.meta and a is not null group by 1
