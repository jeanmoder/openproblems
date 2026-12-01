-- every funded project matched to microfields by its own words. from the candidates in award_gram:
--   a name is dropped when grant text uses it far more often than papers carry it as a keyword (over 300 projects, and over twice the papers for a single word,
--     three times for a phrase): an ordinary word or stock phrase ("improve", "critical role"), not a subject
--   a single word is dropped when it is part of a longer matched phrase ("history" inside "natural history", "cell" inside "fuel cell")
--   a match is kept only if its microfield's field is one of the two fields most of the project's matches point to ("Homer" on an energy-modelling grant goes; ties are kept)
-- at most 8 per project: title matches first, then longer phrases. gid is the project's lead record (awards1.pg).
with c as (select g.gid, g.slug, g.t, g.nw, g.c, k.tfield, k.nn from academia.v2_award_gram g join academia.v2_kw2 k on k.slug = g.slug join academia.v2_kw_textdf d on d.slug = g.slug
           where d.df <= greatest(300, (case when g.nw >= 2 then 3 else 2 end) * k.recent)),
mw as (select gid, array_distinct(flatten(array_agg(split(nn, ' ')))) toks from c where nw >= 2 group by 1),
c2 as (select c.* from c left join mw on mw.gid = c.gid where c.nw >= 2 or mw.toks is null or not contains(mw.toks, c.nn)),
fv as (select gid, tfield, sum(if(nw >= 2, 2, 1)) v from c2 where tfield is not null group by 1, 2),
fr as (select gid, tfield, rank() over (partition by gid order by v desc) fr from fv),
c3 as (select c2.* from c2 left join fr on fr.gid = c2.gid and fr.tfield = c2.tfield where c2.tfield is null or fr.fr <= 2)
select gid, slug, t in_title, r, m from (select *, row_number() over (partition by gid order by t desc, nw desc, c desc, slug) r, least(count(*) over (partition by gid), 8) m from c3) where r <= 8
