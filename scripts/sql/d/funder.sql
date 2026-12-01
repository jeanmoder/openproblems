select funder id, arbitrary(funder_name) name, arbitrary(country) country, count(*) awards, count_if(end_date >= current_date) active, max(start_year) latest_year,
       sum(amount) filter (where currency = 'USD') usd from academia.awards where funder is not null group by 1
