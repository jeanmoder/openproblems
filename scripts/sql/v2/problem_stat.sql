-- counts behind every problems list, per topic: how many statements, of what type, at what stage, needing what kind of work, with how much funding traced.
-- reps counts distinct problems (statements of the same problem by several papers counted once, one statement per paper).
select topic, count(*) n, count(distinct wid) papers, count_if(rep and first) reps, count_if(desk) desk, count_if(stage = 'left open') left_open, count_if(stage = 'addressed in this paper') worked_on, count_if(usd > 0) funded, sum(usd) usd, cast(0 as bigint) meta,
       count_if(kind = 'never studied') k_never, count_if(kind = 'unknown') k_unknown, count_if(kind = 'conflicting evidence') k_conflict, count_if(kind = 'missing resource') k_resource,
       count_if(kind = 'unmet need') k_need, count_if(kind = 'hard problem') k_hard, count_if(kind = 'next step') k_next,
       count_if(wt = 'evidence synthesis') w_synth, count_if(wt = 'data or benchmark') w_data, count_if(wt = 'theory or proof') w_theory, count_if(wt = 'method or software') w_method,
       count_if(wt = 'lab or clinical') w_lab, count_if(wt = 'fieldwork or archive') w_field, count_if(wt = 'interpretation or argument') w_interp, count_if(wt = 'unspecified') w_other
from (select * from academia.v2_problem where topic is not null and not meta) group by 1
