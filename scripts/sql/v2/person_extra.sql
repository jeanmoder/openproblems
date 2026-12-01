-- bucket: mod(id, 512) 512
-- everything about a person beyond the basic record, in one row (name and present institution as printed on their own recent papers): current work, the problems on their papers, awards held, and how they describe and expose themselves
select coalesce(r.id, pp.id, pa.id, c.id) id, r.n, r.preprints, r.latest, r.kws, pp.n_prob, pp.problems, pa.n_awards, pa.n_active, pa.usd award_usd, pa.awards,
       c.orcid, c.homepage, c.homepage_src, c.urls, c.email, c.email_src, c.scholar, c.dept, c.role, c.org, c.stage, c.bio, c.self_kws,
       ai.name, ai.inst inst_now, i.name inst_now_name, i.country inst_now_country, ai.n_inst, ai.last_year, ai.n_recent
from academia.v2_person_recent r full join academia.v2_person_problem pp on pp.id = r.id
full join academia.v2_person_award pa on pa.id = coalesce(r.id, pp.id) full join academia.v2_person_contact c on c.id = coalesce(r.id, pp.id, pa.id)
left join academia.v2_author_inst ai on ai.id = coalesce(r.id, pp.id, pa.id, c.id) left join academia.ref_inst i on i.id = ai.inst
