-- how many funded projects' text contains each microfield name. a single word found in grant text far more often than it is used as a paper keyword
-- is an ordinary word ("improve", "funds", "after"), not a subject, and is not matched (see award_kw, call_kw).
select slug, count(*) df, count_if(t = 1) df_title from academia.v2_award_gram group by 1
