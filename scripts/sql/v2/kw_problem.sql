-- each microfield's leading open problems: statements that name it, one per paper, one per problem
select slug, json_format(cast(array_agg(cast(row(pid, sentence, kind, stage, wt, desk, year, cites, fwci, title, json_parse(people), n_authors, usd, n_same)
        as row(pid bigint, s varchar, kind varchar, stage varchar, wt varchar, desk boolean, year integer, cites integer, fwci double, title varchar, people json, n bigint, usd double, n_same bigint)) order by r) as json)) problems
from (select kp.slug, p.pid, p.sentence, p.kind, p.stage, p.wt, p.desk, p.year, p.cites, p.fwci, p.title, p.people, p.n_authors, p.usd, p.n_same, row_number() over (partition by kp.slug order by p.score desc, p.pid) r
      from academia.v2_kw_prob kp join academia.v2_problem p on p.pid = kp.pid where kp.rep and kp.first) where r <= 40 group by slug
