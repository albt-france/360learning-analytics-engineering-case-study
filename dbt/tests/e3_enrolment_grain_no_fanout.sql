-- E3: fct_enrolments keeps the enrolment grain (one row per learner x cohort, same count as the source), while the
-- legacy Sales tile counts enrolments after a join to submissions and inflates them (fan-out found).
select 'fct_enrolments not unique on its grain' as failure
where (select count(*) from {{ ref('fct_enrolments') }})
   <> (select count(distinct learner_key || cohort_code) from {{ ref('fct_enrolments') }})
union all
select 'fct_enrolments lost or added rows'
where (select count(*) from {{ ref('fct_enrolments') }}) <> (select count(*) from {{ source('oulad', 'studentInfo') }})
union all
select 'legacy fan-out not detected'
where (select enrolments from {{ ref('legacy_sales_dashboard') }}) <= 2 * (select count(*) from {{ ref('fct_enrolments') }})
