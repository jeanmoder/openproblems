-- every award (grant) on record, trimmed. "active" is decided at read time from end_date.
create table academia.awards with (format='parquet', write_compression='zstd', external_location='s3://${ACADEMIA_WORKS}/w1/awards/') as
select cast(replace(id,'https://openalex.org/G','') as bigint) gid, substr(display_name,1,300) title, substr(description,1,600) description,
       funder_award_id award_no, amount, currency, try_cast(replace(funder.id,'https://openalex.org/F','') as bigint) funder, funder.display_name funder_name,
       funding_type, funder_scheme scheme, provenance, start_date, end_date, coalesce(start_year, year(start_date)) start_year,
       trim(coalesce(lead_investigator.given_name,'') || ' ' || coalesce(lead_investigator.family_name,'')) pi, lead_investigator.orcid pi_orcid,
       coalesce(element_at(institution_awarded,1).display_name, lead_investigator.affiliation.name) inst_name,
       try_cast(replace(element_at(institution_awarded,1).id,'https://openalex.org/I','') as bigint) inst,
       coalesce(element_at(institution_awarded,1).country_code, lead_investigator.affiliation.country) country,
       landing_page_url url, funded_outputs_count outputs, try_cast(replace(primary_topic.id,'https://openalex.org/T','') as integer) topic
from academia.oa_awards
