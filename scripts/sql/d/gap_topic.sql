-- open problems stated in abstracts, per topic, with their type and the people on the paper
with g as (select wid, arbitrary(sentence) sentence from academia.gaps where regexp_like(sentence, '^\s*[A-Z]') group by wid),
x as (select s.topic k, s.wid, trim(g.sentence) sentence, s.year, s.cites, s.fwci, s.topic, s.title, s.source, element_at(s.authors,1) author, s.n_authors,
        row_number() over (partition by s.topic order by regexp_like(lower(g.sentence), '(are|is|were|was) (also |then |finally )?(discussed|outlined|highlighted|presented|proposed|explored|suggested|identified|provided|summarized|summarised|addressed|given)|(we|this (paper|review|survey|article|study|chapter|work)|the (paper|review|survey|authors?)|finally|it) [^.]{0,80}(discuss|outline|highlight|identif|provide|propos|present|suggest|summari|conclud|address|review)') asc, least(coalesce(s.fwci,0),50) desc, s.cites desc) r
      from g join academia.slim s on s.wid = g.wid  where coalesce(s.fwci,0) < 200),
top as (select * from x where r <= 60),
ppl as (select t.k, t.wid, json_format(cast(array_agg(cast(row(p.id, p.name) as row(id bigint, name varchar)) order by o) as json)) people
        from top t join academia.slim s on s.wid = t.wid cross join unnest(slice(s.authors,1,6)) with ordinality u(a, o) join academia.ref_people p on p.id = a group by 1, 2)
select top.*, case when regexp_like(lower(sentence), 'unmet|knowledge gap') then 'need'
            when regexp_like(lower(sentence), 'challenge|bottleneck') then 'challenge'
            when regexp_like(lower(sentence), 'controversial|unresolved|open (question|problem|issue)|debate') then 'unresolved'
            when regexp_like(lower(sentence), 'unknown|unclear|understood|little is known|elusive|to be (determined|elucidated|established|explored)') then 'unknown'
            else 'next step' end kind, rs.name source_name, p.name author_name, ppl.people
from top left join academia.ref_sources rs on rs.id = top.source left join academia.ref_people p on p.id = top.author left join ppl on ppl.k = top.k and ppl.wid = top.wid order by top.k, top.r
