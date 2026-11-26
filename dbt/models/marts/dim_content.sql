-- One row per content item and its type (resource, quiz, forum...).
select
    content_id,
    cohort_code,
    activity_type,
    planned_week_from,
    planned_week_to
from {{ ref('stg_oulad__content') }}
