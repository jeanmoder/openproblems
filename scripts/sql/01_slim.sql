-- every real work since 2021, trimmed to what the map needs. xpac (the low-quality add-on, incl. bulk dataset deposits) is left out.
create table academia.slim with (format='parquet', write_compression='zstd', external_location='s3://${ACADEMIA_WORKS}/w1/slim/') as
select cast(replace(id,'https://openalex.org/W','') as bigint) wid, substr(title,1,300) title, publication_year year, type,
       cited_by_count cites, fwci, try_cast(replace(primary_topic.id,'https://openalex.org/T','') as integer) topic,
       try_cast(replace(primary_location.source.id,'https://openalex.org/S','') as bigint) source, primary_location.source.type source_type,
       transform(slice(keywords,1,8), k -> replace(k.id,'https://openalex.org/keywords/','')) kws,
       transform(slice(authorships,1,25), a -> try_cast(replace(a.author.id,'https://openalex.org/A','') as bigint)) authors,
       cardinality(authorships) n_authors
from academia.oa_works
where publication_year between 2021 and 2026 and not coalesce(is_xpac,false) and not coalesce(is_paratext,false) and not coalesce(is_retracted,false)
  and title is not null and primary_topic.id is not null
  and type in ('article','review','preprint','conference-paper','conference-abstract','book-chapter','book','dissertation','report')
