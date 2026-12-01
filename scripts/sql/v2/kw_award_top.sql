-- the funded projects to show under a microfield: running ones first, then those naming it in the title, then the largest and most recent. one row per project.
select * from (select k.slug k, w.gid, w.title, w.funder, w.funder_name, w.p_usd usd, w.amount, w.currency, w.scheme, w.p_start start_date, w.p_end end_date, w.pi, w.inst, w.inst_name, w.country, w.url, k.in_title, w.active, w.est, w.p_n n,
       row_number() over (partition by k.slug order by w.active desc, k.in_title desc, coalesce(w.p_usd, 0) / k.m desc, w.p_start desc nulls last) r
  from academia.v2_award_kw k join academia.v2_awards1 w on w.gid = k.gid where w.lead and length(w.title) >= 10) where r <= 10
