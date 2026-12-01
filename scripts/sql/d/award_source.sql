select provenance source, count(*) awards, count_if(end_date >= current_date) active, max(start_year) filter (where start_year <= 2030) latest_year,
       count(distinct funder) funders, count_if(length(pi) > 1) with_pi, count(topic) with_topic from academia.awards group by 1
