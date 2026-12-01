-- funded projects a person leads (one row per project, see awards1). matched by the ORCID on the award where there is one, otherwise by first and last name within the awarded institution,
-- and only when exactly one person in our data fits. a namesake at the same institution who is not in our data would be a wrong match.
with pk as (select id, inst, element_at(split(trim(nm), ' '), 1) f, element_at(split(trim(nm), ' '), -1) l from (select id, inst, lower(regexp_replace(name, '[^A-Za-z ]', '')) nm from academia.ref_people_all where inst is not null)),
uq as (select inst, f, l, min(id) id from pk where length(f) >= 2 and length(l) >= 2 and f <> l group by 1, 2, 3 having count(*) = 1),
ak as (select gid, inst, orc, element_at(split(trim(nm), ' '), 1) f, element_at(split(trim(nm), ' '), -1) l from (select gid, inst, replace(pi_orcid, 'https://orcid.org/', '') orc, lower(regexp_replace(pi, '[^A-Za-z ]', '')) nm from academia.v2_awards1 where lead and length(pi) > 3)),
m as (select ak.gid, coalesce(po.id, uq.id) id, (po.id is not null) by_orcid from ak left join academia.ref_people_o po on po.orcid = ak.orc and length(ak.orc) > 5 left join uq on uq.inst = ak.inst and uq.f = ak.f and uq.l = ak.l where coalesce(po.id, uq.id) is not null)
select m.id, count(*) n_awards, count_if(w.active) n_active, sum(w.p_usd) usd,
  json_format(cast(max_by(cast(row(w.gid, w.title, w.funder_name, w.funder, w.p_usd, w.p_start, w.p_end, w.url, w.scheme) as row(gid bigint, title varchar, funder_name varchar, funder bigint, usd double, start_date varchar, end_date varchar, url varchar, scheme varchar)),
                         coalesce(date_diff('day', date '1990-01-01', w.start_date), 0), 10) as json)) awards
from m join academia.v2_awards1 w on w.gid = m.gid group by 1
