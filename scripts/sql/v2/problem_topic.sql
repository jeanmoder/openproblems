-- bucket: mod(topic, 256) 256
-- every topic's problems in rank order (up to 2,000), so a topic's list can be paged and filtered by type, stage and kind of work.
-- one statement per paper and per problem comes first (rep and first); the rest follow.
select topic, r, pid, sentence, kind, stage, wt, desk, meta, year, cites, fwci, title, people, n_authors, usd, score, kws, n_same, (rep and first) lead
from (select *, row_number() over (partition by topic order by (rep and first) desc, score desc, pid) r from academia.v2_problem where topic is not null and not meta) where r <= 2000
