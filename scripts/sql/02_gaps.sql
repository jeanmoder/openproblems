-- open problems in the authors' own words: sentences from abstracts (2022+, English) that say something is unknown, unresolved or needed.
-- abstracts are stored as word -> positions; they are rebuilt only for the ones that contain a cue word.
create table academia.gaps with (format='parquet', write_compression='zstd', external_location='s3://${ACADEMIA_WORKS}/w1/gaps/') as
with cand as (
  select cast(replace(id,'https://openalex.org/W','') as bigint) wid, publication_year year, cited_by_count cites, fwci,
         try_cast(replace(primary_topic.id,'https://openalex.org/T','') as integer) topic,
         try(array_join(transform(array_sort(flatten(transform(map_entries(cast(json_parse(abstract_inverted_index) as map(varchar, array(integer)))),
              e -> transform(e[2], p -> cast(row(p, e[1]) as row(p integer, w varchar)))))), x -> x.w), ' ')) txt
  from academia.oa_works
  where publication_year between 2022 and 2026 and language = 'en' and not coalesce(is_xpac,false) and not coalesce(is_retracted,false)
    and type in ('article','review','preprint','conference-paper') and primary_topic.id is not null
    and length(abstract_inverted_index) between 400 and 30000
    and regexp_like(abstract_inverted_index, '"(unresolved|unclear|unknown|elusive|understood|open|unmet|gaps?|bottlenecks?|[Ff]uture|[Ff]urther)[".,;:]')
)
select wid, year, cites, fwci, topic, s sentence
from cand cross join unnest(slice(regexp_extract_all(txt,
  '(?i)[^.?!]{0,350}(remains? (largely |poorly |still |an? |a major |a key )?(open|unresolved|unclear|unknown|elusive|controversial|poorly understood|to be (determined|elucidated|established|explored))|(is|are) (still |yet |currently |largely )?(unknown|unclear|unresolved|poorly understood|not (yet|well|fully|completely) (understood|known|established|resolved))|open (problems?|questions?|challenges?|issues?)|little is known|(major|key|critical|fundamental|grand|central|outstanding) (open |unresolved |unsolved )?(challenges?|bottlenecks?|questions?|unmet needs?)|unmet (clinical |medical )?needs?|knowledge gaps?|(future|further) (work|research|studies|investigations?) (is|are|should|will be|must|need) )[^.?!]{0,300}[.?!]'), 1, 2)) t(s)
where txt is not null and length(s) between 60 and 600
