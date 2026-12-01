select * from (select funder k, gid, title, funder, funder_name, amount, currency, scheme, funding_type, start_date, end_date, pi, pi_orcid, inst, inst_name, country, url, outputs, topic, row_number() over (partition by funder order by (end_date >= current_date) desc nulls last, start_date desc nulls last) r from academia.awards where funder is not null) where r <= 30
 order by k, r
