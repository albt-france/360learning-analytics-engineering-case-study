-- Grain: learner x cohort x calendar day x content type (aggregated BEFORE any key is set: the source is not unique).
-- counts_as_active = the click happened before the learner unregistered (withdrawn learners stop counting as active).
with clicks as (
    select * from {{ ref('stg_oulad__clicks') }}
),
content as (
    select content_id, activity_type from {{ ref('stg_oulad__content') }}
),
enrol as (
    select learner_key, cohort_code, unregistration_day from {{ ref('stg_oulad__enrolments') }}
),
cohorts as (
    select cohort_code, program_code, presentation_code, cohort_start_date from {{ ref('stg_oulad__cohorts') }}
)
select
    substr(md5(c.learner_key || c.cohort_code || cast(c.day_offset as varchar) || ct.activity_type), 1, 16) as activity_key,
    c.learner_key,
    c.cohort_code,
    co.program_code,
    co.presentation_code,
    co.cohort_start_date + c.day_offset                       as activity_date,
    c.day_offset,
    ct.activity_type,
    (e.unregistration_day is null or c.day_offset <= e.unregistration_day) as counts_as_active,
    sum(c.clicks)                                            as clicks,
    count(distinct c.content_id)                             as content_items
from clicks c
join content ct on ct.content_id = c.content_id
join cohorts co on co.cohort_code = c.cohort_code
left join enrol e on e.learner_key = c.learner_key and e.cohort_code = c.cohort_code
group by all
