-- candidate matches between funded projects and microfield names: phrases of two to six words in a project's title and description,
-- single words of five letters or more in its title, and single words used at least twice in its description. only names safe to match are used (kw2.specific),
-- and never a name that is a shortened form of its own identifier ("Reconstruction" for the Reconstruction era). award_kw applies the remaining rules.
with k as (select nn, max_by(slug, works) slug, cardinality(split(nn, ' ')) nw from academia.v2_kw2 where specific and cardinality(split(slug, '-')) <= cardinality(split(nn, ' ')) group by nn having cardinality(split(nn, ' ')) <= 6),
a as (select w.gid, filter(split(trim(regexp_replace(lower(coalesce(o.display_name, '')), '[^a-z0-9]+', ' ')), ' '), x -> x <> '') tw,
        filter(split(trim(regexp_replace(lower(substr(coalesce(o.description, ''), 1, 2500)), '[^a-z0-9]+', ' ')), ' '), x -> x <> '') dw
      from academia.v2_awards1 w join academia.oa_awards o on cast(replace(o.id,'https://openalex.org/G','') as bigint) = w.gid where w.lead and w.research and (length(o.display_name) >= 15 or length(o.description) >= 80)),
g as (select gid, array_join(x, ' ') gram, 1 t from a cross join unnest(concat(ngrams(tw, 2), ngrams(tw, 3), ngrams(tw, 4), ngrams(tw, 5), ngrams(tw, 6), transform(filter(tw, w -> length(w) >= 5), w -> array[w]))) u(x) where cardinality(tw) >= 1
      union all select gid, array_join(x, ' '), 0 from a cross join unnest(concat(ngrams(dw, 2), ngrams(dw, 3), ngrams(dw, 4), ngrams(dw, 5), ngrams(dw, 6), transform(filter(dw, w -> length(w) >= 5), w -> array[w]))) u(x) where cardinality(dw) >= 6)
select g.gid, k.slug, max(g.t) t, arbitrary(k.nw) nw, count(*) c from g join k on k.nn = g.gram group by 1, 2 having arbitrary(k.nw) >= 2 or max(g.t) = 1 or count(*) >= 2
