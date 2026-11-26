-- One row per learner submission of an assessment.
select
    try_cast(id_assessment as integer)               as assessment_id,
    {{ learner_key('id_student') }}                   as learner_key,
    try_cast(date_submitted as integer)              as submitted_day,
    is_banked = '1'                                  as is_banked,
    try_cast(score as double)                        as score           -- '?' -> null
from {{ source('oulad', 'studentAssessment') }}
