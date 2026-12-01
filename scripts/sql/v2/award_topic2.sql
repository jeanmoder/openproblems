-- a funded project's topics: the topics of the microfields its text names, weighted by how many of them fall in each; where the text names none, the topic the source filed it under. gid is the project's lead record.
with kt as (select a.gid, k.topic, count(*) c from academia.v2_award_kw a join academia.v2_kw2 k on k.slug = a.slug where k.topic is not null group by 1, 2),
tot as (select gid, sum(c) s from kt group by 1)
select kt.gid, kt.topic, cast(kt.c as double) / tot.s frac, 'text' via from kt join tot on tot.gid = kt.gid
union all select w.gid, w.topic, 1e0, 'filed' from academia.v2_awards1 w left join tot on tot.gid = w.gid where w.lead and w.topic is not null and tot.gid is null
