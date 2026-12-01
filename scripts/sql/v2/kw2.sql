-- every microfield, with what we know about how specific it is.
--   topic     OpenAlex's placement, or (placed = true) the topic most of its papers since 2021 belong to, when >= 3 papers and a quarter of them agree
--   share     the fraction of its papers since 2021 that fall in its single most common topic: low = a cross-cutting term, not a field
--   junk      a fragment rather than a term (starts or ends with a function word, bare numbers, boilerplate phrases)
--   tfield    the field most of its papers fall in, and fshare the fraction that do
--   specific  safe to match text against: not junk, used on >= 5 recent papers, concentrated in a topic (share >= 0.10 for one word, 0.02 for phrases)
--             and not split between fields (fshare >= 0.5 for one word, 0.35 for phrases)
with m as (select kw slug, topic, n, tot from (select kw, topic, count(*) n, sum(count(*)) over (partition by kw) tot, row_number() over (partition by kw order by count(*) desc) r
                                               from academia.slim cross join unnest(kws) t(kw) where topic is not null group by 1, 2) where r = 1),
b as (select k.slug, k.name, k.description, try_cast(substr(k.topic, 2) as integer) t0, m.topic mt, m.n, m.tot, k.works, k.cites, cast(m.n as double) / nullif(m.tot, 0) share, kf.field tfield, kf.share fshare,
             trim(regexp_replace(lower(k.name), '[^a-z0-9]+', ' ')) nn from academia.ref_keywords_full k left join m on m.slug = k.slug left join academia.v2_kw_field kf on kf.slug = k.slug and kf.rk = 1),
j as (select *, split(nn, ' ') toks,
        ARRAY['a','an','the','of','and','or','in','on','for','to','with','by','from','as','at','s','more','than','is','are','be','its','their','this','that','these','those','into','via','vs','versus','based','using','between','among','within','without','across','during','under','over','per','it','we','our','new','novel','other','such','both','each','all','some','any','no','not','can','may','will','has','have','had','was','were','been','also','et','al','i','ii','iii','one','two','three','d','t','e','g'] sw from b)
select slug, name, description, coalesce(t0, case when n >= 3 and share >= 0.25 then mt end) topic, (t0 is null and n >= 3 and share >= 0.25) placed, works, cites, coalesce(tot, 0) recent, nn, share, junk, tfield, fshare,
       (not junk and coalesce(tot, 0) >= 5 and share >= (case when cardinality(toks) = 1 then 0.10 else 0.02 end) and coalesce(fshare, 0) >= (case when cardinality(toks) = 1 then 0.5 else 0.35 end)) specific
from (select *, (length(nn) < 4 or regexp_like(nn, '^[0-9 ]+$') or contains(sw, element_at(toks, 1)) or contains(sw, element_at(toks, -1))
        or nn in ('case study','case studies','data analysis','systematic review','literature review','research project','united states','new york','long term','short term','high school','state of the art','real time','large scale','small scale',
                  'principal investigator','graduate students','undergraduate students','broader impacts','intellectual merit','research program','proposed research','north america','south africa','latin america','united kingdom','european union',
                  'new zealand','hong kong','research and development','training program','core facility','pilot study','specific aims','public health relevance','project summary','career development','higher education','professional development',
                  'research training','data collection','data management','project management','quality control','young people','older adults','follow up','high quality','low cost','high performance','high resolution','high throughput',
                  'wide range','first time','world war','san francisco','los angeles','national institutes of health','national science foundation','future research','future work','further research','recent advances','recent developments',
                  'important role','key role','crucial role','significant role','current study','present study','previous studies','recent studies','results show','results showed','study aims','open access','conference paper','research article')) junk from j)
