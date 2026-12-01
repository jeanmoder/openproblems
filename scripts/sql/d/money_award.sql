-- every award with a declared amount, in US dollars. rates are fixed and approximate (no historical conversion, no inflation adjustment).
-- amounts that are implausible for their funder (over $50M and over 200x that funder's median) are left out as data errors,
-- and so is every award of a funder whose median award exceeds $20M (one registry reports amounts in a broken unit).
with fx(c, r) as (values ('USD',1.0),('EUR',1.08),('JPY',0.0067),('CAD',0.73),('CNY',0.14),('GBP',1.27),('TWD',0.031),('CHF',1.13),('MXN',0.055),('SEK',0.095),('AUD',0.66),('NOK',0.093),
  ('CLP',0.0011),('CZK',0.043),('PLN',0.25),('HKD',0.128),('DKK',0.145),('BRL',0.19),('ARS',0.001),('ILS',0.27),('NZD',0.60),('PHP',0.017),('COP',0.00025),('UYU',0.025),('INR',0.012)),
a as (select cast(replace(id,'https://openalex.org/G','') as bigint) gid, amount * r usd, funder.display_name funder, coalesce(try_cast(replace(funder.id,'https://openalex.org/F','') as bigint), 0) fid,
        funding_type, funder_scheme scheme, date_diff('month', start_date, end_date) months, year(start_date) y,
        transform(funded_outputs, w -> try_cast(replace(w,'https://openalex.org/W','') as bigint)) outputs, cardinality(funded_outputs) n_out,
        try_cast(replace(primary_topic.id,'https://openalex.org/T','') as integer) topic, provenance
      from academia.oa_awards2 join fx on c = currency where amount > 0),
m as (select fid, approx_percentile(usd, 0.5) med from a group by 1)
select a.* from a join m on m.fid = a.fid where a.usd >= 500 and not (a.usd > 5e7 and a.usd > 200 * m.med) and (m.med < 2e7 or a.fid = 0)
