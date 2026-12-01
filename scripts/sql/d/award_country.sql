select country, count(*) awards, count_if(end_date >= current_date) active from academia.awards where length(country) = 2 group by 1
