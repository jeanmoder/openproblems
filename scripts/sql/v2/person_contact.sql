-- how to reach a person and how they describe themselves. sources, in order of trust: links already on file (Wikidata, CSRankings),
-- DBLP homepages, then what the person published on their own ORCID record (links, public e-mail, department, job title, keywords, bio).
with o as (select p.id, o.orcid, o.keywords, o.bio, o.dept, o.role, o.org, o.emails,
                  try(cast(json_parse(o.urls) as array(array(varchar)))) urls
           from academia.orcid o join academia.ref_people_o p on p.orcid = o.orcid),
o2 as (select id, arbitrary(orcid) orcid, arbitrary(keywords) keywords, arbitrary(bio) bio, arbitrary(dept) dept, arbitrary(role) role, arbitrary(org) org, arbitrary(emails) emails, arbitrary(urls) urls from o group by id),
c as (select p.id, max(c.homepage) dblp, max(c.email) wd_email, max(c.scholar) scholar from academia.ref_contact c join academia.ref_people_o p on p.orcid = c.orcid group by 1),
h as (select id, homepage, homepage_src from academia.ref_people_all where homepage is not null),
ids as (select id from o2 union select id from c union select id from h)
select i.id, o2.orcid,
       coalesce(h.homepage, c.dblp, element_at(filter(o2.urls, u -> not regexp_like(lower(u[2]), 'linkedin\.|researchgate\.|twitter\.|x\.com/|facebook\.|instagram\.|scholar\.google|orcid\.org|scopus\.|publons|webofscience|academia\.edu|youtube\.|github\.com|loop\.frontiersin|mendeley|semanticscholar|wikipedia\.')), 1)[2]) homepage,
       case when h.homepage is not null then h.homepage_src when c.dblp is not null then 'dblp' when o2.urls is not null then 'orcid' end homepage_src,
       json_format(cast(slice(o2.urls, 1, 10) as json)) urls,
       coalesce(element_at(o2.emails, 1), c.wd_email) email, case when cardinality(o2.emails) > 0 then 'orcid' when c.wd_email is not null then 'wikidata' end email_src,
       c.scholar, o2.dept, o2.role, o2.org,
       case when regexp_like(lower(o2.role), 'ph\.?d|doctoral (student|candidate|researcher)|graduate student|grad student|doctorand|master|msc student|undergraduate|student') then 'student'
            when regexp_like(lower(o2.role), 'post-?doc|research fellow|research associate|postgraduate research') then 'postdoc'
            when regexp_like(lower(o2.role), 'professor|lecturer|reader|chair|faculty|principal investigator|group leader|director|head of|dean|docent|privatdozent|maître|profesor|professeur') then 'faculty'
            when regexp_like(lower(o2.role), 'scientist|researcher|engineer|analyst|investigator|specialist|physician|clinician|consultant|curator|librarian') then 'researcher' end stage,
       substr(o2.bio, 1, 1500) bio, json_format(cast(slice(o2.keywords, 1, 20) as json)) self_kws
from ids i left join o2 on o2.id = i.id left join c on c.id = i.id left join h on h.id = i.id
