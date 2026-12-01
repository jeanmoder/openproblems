-- which problems belong to which microfield. a statement on a paper tagged with a microfield counts toward it only if
--   the paper's field holds at least a tenth of the microfield's papers (so "homer" the poet does not collect energy modelling and synapse proteins), and
--   the statement, its paper's title or the following sentence names the microfield: every word of a one- or two-word name, the head word and two thirds of the words of a longer one
with p as (select pid, wid, topic, kws, score, stage, desk, usd, rep, first, lower(sentence || ' ' || coalesce(title, '') || ' ' || coalesce(ctx, '')) txt from academia.v2_problem where not meta and topic is not null),
j as (select kw slug, p.pid, p.wid, p.topic, p.score, p.stage, p.desk, p.usd, p.rep, p.first, p.txt,
        transform(filter(split(k.nn, ' '), w -> length(w) >= 4), w -> regexp_replace(w, '(ies|es|s|y)$', '')) st, regexp_replace(element_at(split(k.nn, ' '), -1), '(ies|es|s|y)$', '') head
      from p cross join unnest(p.kws) t(kw) join academia.v2_kw2 k on k.slug = kw and not k.junk join academia.tlin l on l.topic = p.topic join academia.v2_kw_field f on f.slug = kw and f.field = l.field and f.near)
select slug, pid, wid, topic, score, stage, desk, usd, rep, first from j
where strpos(txt, head) > 0 and cardinality(filter(st, s -> length(s) >= 3 and strpos(txt, s) > 0)) >= (case when cardinality(st) <= 2 then cardinality(st) else ceil(cardinality(st) * 2e0 / 3) end)
