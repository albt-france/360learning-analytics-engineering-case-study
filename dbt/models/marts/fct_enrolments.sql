-- Grain: one enrolment (learner x cohort). Source of truth for completion, withdrawal and the day-28 risk flag.
-- is_at_risk_day28 uses ONLY activity up to day 28 (event E5): bottom quartile of clicks within the cohort,
-- among learners still enrolled on day 28.
with s as (
    select * from {{ ref('int_enrolment_status') }}
),
m as (
    select * from {{ ref('stg_sim__learner_account_map') }}
),
a as (
    select account_id, plan, sector from {{ ref('dim_account') }}
),
ranked as (
    select
        s.*,
        case when s.is_started and s.is_enrolled_at_day28
             then percent_rank() over (partition by s.cohort_code, (s.is_started and s.is_enrolled_at_day28)
                                       order by s.clicks_to_day28)
        end as day28_click_percentile
    from s
)
select
    r.enrolment_key,
    r.learner_key,
    m.account_id,
    a.plan,
    a.sector,
    r.program_code,
    r.presentation_code,
    r.cohort_code,
    r.cohort_year,
    r.cohort_start_date,
    r.cohort_end_date,
    r.final_result,
    r.enrolment_status,
    r.is_started,
    r.is_completed,
    r.is_withdrawn_after_start,
    r.is_enrolled_at_day28,
    r.unregistration_day,
    r.unregistration_date,
    r.days_to_complete,
    r.total_clicks,
    r.clicks_to_day28,
    coalesce(r.day28_click_percentile < 0.25, false) as is_at_risk_day28
from ranked r
left join m using (learner_key)
left join a using (account_id)
