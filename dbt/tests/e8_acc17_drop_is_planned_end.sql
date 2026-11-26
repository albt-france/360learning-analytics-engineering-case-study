-- E8: request R10 says "ACC17 active learners -100%, week of 2014-10-20". The legacy rule flags it, but the
-- account's only cohort had reached the end of its presentation: a planned end of programme, measured here.
with w as (
    select * from {{ ref('fct_account_weekly') }} where account_id = 'ACC17' and week_start = date '2014-10-20'
),
c as (
    select count(distinct cohort_code) as n_cohorts, max(cohort_end_date) as last_end
    from {{ ref('fct_enrolments') }} where account_id = 'ACC17'
)
select 'legacy rule did not flag ACC17' as failure from w where not naive_drop_flag
union all
select 'ACC17 does not have a single cohort ended before the alert' from c
where n_cohorts <> 1 or last_end >= date '2014-10-20'
union all
select 'ACC17 still had a running cohort' from w where running_cohorts > 0
