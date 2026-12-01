-- open calls matched to microfields by the words of their titles, under the same rules as funded projects: exact names only, no ordinary words, and no single word that is part of a longer matched phrase
with k as (select k.nn, max_by(k.slug, k.works) slug, max_by(k.topic, k.works) topic, cardinality(split(k.nn, ' ')) nw from academia.v2_kw2 k left join academia.v2_kw_textdf d on d.slug = k.slug
           where k.specific and cardinality(split(k.slug, '-')) <= cardinality(split(k.nn, ' ')) and coalesce(d.df, 0) <= greatest(300, (case when cardinality(split(k.nn, ' ')) >= 2 then 3 else 2 end) * k.recent) group by k.nn having cardinality(split(k.nn, ' ')) <= 6),
c as (select feed, id, filter(split(trim(regexp_replace(lower(title), '[^a-z0-9]+', ' ')), ' '), w -> w <> '') tw from academia.ref_calls),
g as (select feed, id, array_join(x, ' ') gram from c cross join unnest(concat(ngrams(tw, 2), ngrams(tw, 3), ngrams(tw, 4), ngrams(tw, 5), ngrams(tw, 6), transform(filter(tw, w -> length(w) >= 5), w -> array[w]))) u(x) where cardinality(tw) >= 1),
m as (select distinct g.feed, g.id, k.slug, k.topic, k.nw, k.nn from g join k on k.nn = g.gram),
mw as (select feed, id, array_distinct(flatten(array_agg(split(nn, ' ')))) toks from m where nw >= 2 group by 1, 2)
select m.feed, m.id, m.slug, m.topic from m left join mw on mw.feed = m.feed and mw.id = m.id where m.nw >= 2 or mw.toks is null or not contains(mw.toks, m.nn)
