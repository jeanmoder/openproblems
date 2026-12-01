-- the candidate queue: problems the paper leaves open that the rule-based screen says need no lab, clinic, archive or fieldwork, best 60 per field and kind of work.
-- one per paper and per problem, with enough subject matter in the sentence to act on. this is what a case worker (a forward-deployed engineer, or an agent under one) triages first.
select * from (select l.field, p.pid, p.sentence, p.ctx, p.kind, p.stage, p.wt, p.year, p.cites, p.fwci, p.title, p.people, p.n_authors, p.usd, p.topic, p.aim, p.score, p.n_same,
        row_number() over (partition by l.field, p.wt order by p.score desc, p.pid) r
      from academia.v2_problem p join academia.tlin l on l.topic = p.topic
      where p.desk and not p.meta and p.rep and p.first and p.stage = 'left open' and p.ncw >= 6 and length(p.sentence) >= 90 and p.people is not null) where r <= 60
