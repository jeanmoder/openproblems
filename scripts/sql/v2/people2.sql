-- who is active in each topic and subfield now. ranked by the summed impact of their ten best papers there since 2023, where a paper's impact is its citations
-- against the field's norm, shrunk toward the norm when citations are few and capped at 15x, and counted in full only for its first and last author
-- (other authors get 2/n of it, at least a fifth), so one much-cited paper cannot carry all its co-authors to the top.
-- at least three papers, one of them as first or last author; papers with over 30 authors do not count; profiles with over 200 papers since 2023 are left out
-- (merged identities and paper mills); at most two people whose best paper is the same paper.
with wa as (select n.node, a author, s.wid, s.title, s.kws, s.cites,
              least((s.cites + 5e0) / ((case when coalesce(s.fwci, 0) > 0 and s.cites > 0 then s.cites / s.fwci else 1e0 end) + 5e0), 15) * (case when o = 1 or o = s.n_authors then 1e0 else greatest(0.2, 2e0 / s.n_authors) end) f,
              (o = 1 or o = s.n_authors) lead
            from academia.slim s join academia.tnode n on n.topic = s.topic and n.lvl >= 2 cross join unnest(s.authors) with ordinality t(a, o) where s.year >= 2023 and s.n_authors <= 30 and a is not null),
pa as (select node, author, count(*) n, reduce(slice(reverse(array_sort(array_agg(f))), 1, 10), 0e0, (s, x) -> s + x, s -> s) imp, sum(cites) cites, max_by(title, f * 1000000 + cites, 3) titles, max_by(wid, f) bestw
       from wa group by 1, 2 having count(*) between 3 and 200 and count_if(lead) >= 1),
cap as (select *, row_number() over (partition by node, bestw order by imp desc, author) pw from pa),
top as (select * from (select *, row_number() over (partition by node order by imp desc, n desc, author) r from cap where pw <= 2) where r <= 120),
kw as (select w.node, w.author, kk, count(*) c from wa w join top t on t.node = w.node and t.author = w.author cross join unnest(w.kws) u(kk) join academia.v2_kw2 k2 on k2.slug = kk and not k2.junk group by 1, 2, 3),
ks as (select node, author, slice(array_agg(replace(kk, '-', ' ') order by c desc), 1, 8) kws from kw group by 1, 2)
select top.node, top.r, top.author id, top.n recent_works, top.imp impact, top.cites recent_cites, top.titles, ks.kws from top left join ks on ks.node = top.node and ks.author = top.author
