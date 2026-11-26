-- One row per assessment of a cohort.
select
    try_cast(id_assessment as integer)               as assessment_id,
    code_module || '-' || code_presentation          as cohort_code,
    assessment_type,
    try_cast(date as integer)                        as due_day,       -- null for some final exams
    try_cast(weight as double)                       as weight_pct
from {{ source('oulad', 'assessments') }}
