-- Grain: one enrolment. Lifecycle flags with calendar dates (calendar dates are built by assumption, docs/assumptions.md).
with e as (
    select * from {{ ref('stg_oulad__enrolments') }}
),
co as (
    select * from {{ ref('stg_oulad__cohorts') }}
),
act as (
    select learner_key, cohort_code,
           sum(clicks)                                   as total_clicks,
           sum(clicks) filter (where day_offset <= 28)   as clicks_to_day28,
           max(day_offset)                               as last_active_day
    from {{ ref('int_learner_daily_activity') }}
    group by all
),
sub as (
    select s.learner_key, a.cohort_code, max(s.submitted_day) as last_submitted_day
    from {{ ref('stg_oulad__assessment_submissions') }} s
    join {{ ref('stg_oulad__assessments') }} a using (assessment_id)
    group by all
)
select
    e.enrolment_key,
    e.learner_key,
    e.program_code,
    e.presentation_code,
    e.cohort_code,
    co.cohort_year,
    co.cohort_start_date,
    co.cohort_end_date,
    e.previous_attempts,
    e.studied_credits,
    e.final_result,
    e.registration_day,
    e.unregistration_day,
    co.cohort_start_date + e.unregistration_day                          as unregistration_date,
    (e.unregistration_day is null or e.unregistration_day > 0)           as is_started,
    e.final_result in ('Pass', 'Distinction')                            as is_completed,
    e.final_result = 'Withdrawn'
        and (e.unregistration_day is null or e.unregistration_day > 0)   as is_withdrawn_after_start,
    (e.unregistration_day is null or e.unregistration_day > 28)          as is_enrolled_at_day28,
    case
        when e.unregistration_day is not null and e.unregistration_day <= 0 then 'withdrawn_before_start'
        when e.final_result = 'Withdrawn' then 'withdrawn'
        when e.final_result in ('Pass', 'Distinction') then 'completed'
        else 'not_completed'
    end                                                                  as enrolment_status,
    case when e.final_result in ('Pass', 'Distinction') then sub.last_submitted_day end as days_to_complete,
    coalesce(act.total_clicks, 0)                                        as total_clicks,
    coalesce(act.clicks_to_day28, 0)                                     as clicks_to_day28,
    act.last_active_day
from e
join co using (cohort_code)
left join act on act.learner_key = e.learner_key and act.cohort_code = e.cohort_code
left join sub on sub.learner_key = e.learner_key and sub.cohort_code = e.cohort_code
