-- grants running now, per topic (only awards the source has classified by topic)
select * from (select topic k, gid, title, funder, funder_name, amount, currency, scheme, funding_type, start_date, end_date, pi, pi_orcid, inst, inst_name, country, url, outputs, topic, row_number() over (partition by topic order by start_date desc nulls last, amount desc nulls last) r from academia.awards where topic is not null and end_date >= current_date) where r <= 40
 order by k, r
