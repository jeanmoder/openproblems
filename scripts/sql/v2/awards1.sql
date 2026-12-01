-- award records made countable. the source lists one grant many times (once per year, supplement or partner: 29% of titled records)
-- and lists some awards under both a programme and its parent body (46,000 cases).
--   a copy under a second funder (same title, amount and start date) is dropped; the funder with more awards on record keeps the award
--   exact repeats inside one project (same amount and dates) are dropped
--   pg      the project a record belongs to: same funder, same title, same lead investigator (same institution where no investigator is named)
--   lead    one record per project; p_usd, p_start, p_end, p_n are the project's totals, for lists and counts. dollars are still summed record by record.
--   research  false for records from general government-spending feeds (USAspending, USAID) and for the CDC, whose awards are mostly programme delivery
--           (National Guard facilities, humanitarian aid, immunisation programmes), unless a paper acknowledges the project. only research projects are placed into fields.
--   ractive this record's own period has not ended (dollars 'running now' are summed over these); active is the same for the whole project.
--   active  the project's end date has not passed. where the source gives no end date it is estimated as its last start + the funder's median duration
--           (36 months where the funder gives none) and est is true
with a as (select w.gid, w.title, w.description, w.award_no, w.amount, w.currency, w.funder, w.funder_name, w.funding_type, w.scheme, w.provenance, w.start_date, w.end_date, w.start_year, w.pi, w.pi_orcid, w.inst_name, w.inst, w.country, w.url, w.topic,
             m.usd, m.outputs outs, m.n_out, lower(trim(regexp_replace(coalesce(w.title, ''), '[^A-Za-z0-9]+', ' '))) nt
           from academia.awards w left join academia.d_money_award m on m.gid = w.gid),
fn as (select funder, count(*) fn, approx_percentile(date_diff('month', start_date, end_date), 0.5) filter (where end_date > start_date) fmonths from a where funder is not null group by 1),
mk as (select a.nt, a.amount, a.start_date, max_by(a.funder, fn.fn) keep from a join fn on fn.funder = a.funder where a.amount > 0 and length(a.nt) > 30 and a.start_date is not null group by 1, 2, 3 having count(distinct a.funder) > 1),
b as (select a.* from a left join mk on mk.nt = a.nt and mk.amount = a.amount and mk.start_date = a.start_date where mk.keep is null or mk.keep = a.funder),
c as (select b.*, case when length(nt) >= 15 and (length(pi) > 3 or length(nt) >= 40)
                       then cast(coalesce(funder, 0) as varchar) || '|' || nt || '|' || (case when length(pi) > 3 then lower(pi) else 'i' || cast(coalesce(inst, 0) as varchar) end)
                       else 'g' || cast(gid as varchar) end pk from b),
d as (select *, row_number() over (partition by pk, amount, start_date, end_date order by gid) dup from c),
f as (select d.*, first_value(gid) over (partition by pk order by start_date nulls last, gid) pg, sum(usd) over (partition by pk) p_usd, min(start_date) over (partition by pk) p_start, max(start_date) over (partition by pk) p_last,
             max(end_date) over (partition by pk) p_end, count(*) over (partition by pk) p_n,
             bool_or(not (coalesce(provenance, '') like 'usaspending%' or funder_name = 'Centers for Disease Control and Prevention') or coalesce(n_out, 0) > 0) over (partition by pk) research from d where dup = 1),
g as (select f.*, coalesce(f.p_end, date_add('month', coalesce(fn.fmonths, 36), f.p_last)) p_end1, coalesce(f.end_date, date_add('month', coalesce(fn.fmonths, 36), f.start_date)) r_end from f left join fn on fn.funder = f.funder)
select gid, pg, (gid = pg) lead, title, description, award_no, amount, currency, funder, funder_name, funding_type, scheme, provenance, start_date, end_date, start_year, pi, pi_orcid, inst_name, inst, country, url, topic,
       usd, outs outputs, n_out, coalesce(year(start_date), cast(start_year as integer)) y, date_diff('month', p_start, p_end) p_months,
       p_usd, cast(p_start as varchar) p_start, cast(p_end1 as varchar) p_end, p_n, (p_end is null and p_end1 is not null) est, coalesce(p_end1 >= current_date, false) active, coalesce(r_end >= current_date, false) ractive, research
from g
