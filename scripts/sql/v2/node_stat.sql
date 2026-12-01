-- the numbers shown at the top of every node page, kept small enough to hold in memory
with ps as (select n.node, sum(s.n) n_prob, sum(s.papers) papers, sum(s.desk) desk, sum(s.left_open) left_open, sum(s.worked_on) worked_on, sum(s.funded) funded, sum(s.usd) usd_prob, sum(s.meta) meta,
              sum(s.k_never) k_never, sum(s.k_unknown) k_unknown, sum(s.k_conflict) k_conflict, sum(s.k_resource) k_resource, sum(s.k_need) k_need, sum(s.k_hard) k_hard, sum(s.k_next) k_next,
              sum(s.w_synth) w_synth, sum(s.w_data) w_data, sum(s.w_theory) w_theory, sum(s.w_method) w_method, sum(s.w_lab) w_lab, sum(s.w_field) w_field, sum(s.w_interp) w_interp, sum(s.w_other) w_other, sum(s.reps) reps
            from academia.v2_problem_stat s join academia.tnode n on n.topic = s.topic group by 1),
tm as (select n.node, sum(m.usd) usd_traced, sum(m.usd_problems) usd_traced_p, sum(m.awards) awards_traced from academia.v2_money_topic m join academia.tnode n on n.topic = m.topic group by 1),
ab as (select n.node, count(*) abstracts from academia.abs a join academia.tnode n on n.topic = a.topic group by 1)
select coalesce(ps.node, nm.node, tm.node) node, ps.n_prob, ps.papers, ps.desk, ps.left_open, ps.worked_on, ps.funded, ps.usd_prob, ps.meta, ps.k_never, ps.k_unknown, ps.k_conflict, ps.k_resource, ps.k_need, ps.k_hard, ps.k_next,
       ps.w_synth, ps.w_data, ps.w_theory, ps.w_method, ps.w_lab, ps.w_field, ps.w_interp, ps.w_other, ps.reps, ab.abstracts,
       nm.usd usd_desc, nm.usd_active, nm.awards awards_desc, nm.active awards_active, nm.median_award, nm.p90_award, nm.median_months, tm.usd_traced, tm.usd_traced_p, tm.awards_traced
from ps full join academia.v2_node_money nm on nm.node = ps.node full join tm on tm.node = coalesce(ps.node, nm.node) left join ab on ab.node = coalesce(ps.node, nm.node, tm.node)
