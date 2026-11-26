-- One row per enrolment (learner x cohort). Explicit column list: demographic columns are never selected.
with info as (
    select code_module, code_presentation, id_student, num_of_prev_attempts, studied_credits, final_result
    from {{ source('oulad', 'studentInfo') }}
),
reg as (
    select code_module, code_presentation, id_student, date_registration, date_unregistration
    from {{ source('oulad', 'studentRegistration') }}
)
select
    substr(md5('enrol:' || info.id_student || info.code_module || info.code_presentation), 1, 16) as enrolment_key,
    {{ learner_key('info.id_student') }}                    as learner_key,
    info.code_module                                       as program_code,
    info.code_presentation                                 as presentation_code,
    info.code_module || '-' || info.code_presentation      as cohort_code,
    try_cast(info.num_of_prev_attempts as integer)         as previous_attempts,
    try_cast(info.studied_credits as integer)              as studied_credits,
    info.final_result,
    try_cast(reg.date_registration as integer)             as registration_day,     -- '?' or '' -> null
    try_cast(reg.date_unregistration as integer)           as unregistration_day    -- null = never unregistered
from info
left join reg using (code_module, code_presentation, id_student)
