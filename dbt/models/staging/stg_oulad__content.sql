-- One row per content item of the learning environment.
select
    try_cast(id_site as integer)                     as content_id,
    code_module || '-' || code_presentation          as cohort_code,
    activity_type,
    try_cast(week_from as integer)                   as planned_week_from,
    try_cast(week_to as integer)                     as planned_week_to
from {{ source('oulad', 'vle') }}
