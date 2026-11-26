-- Grain: one submission (learner x assessment).
select
    cast(s.assessment_id as varchar) || '-' || s.learner_key as submission_key,
    s.assessment_id,
    s.learner_key,
    a.cohort_code,
    a.assessment_type,
    a.due_day,
    a.weight_pct,
    s.submitted_day,
    s.submitted_day - a.due_day   as days_late,
    s.is_banked,
    s.score
from {{ ref('stg_oulad__assessment_submissions') }} s
join {{ ref('stg_oulad__assessments') }} a using (assessment_id)
