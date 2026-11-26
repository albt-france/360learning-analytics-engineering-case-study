-- Click rows from the initial load plus the replay batch (event E2), de-duplicated by load:
-- when the same (learner, cohort, content, day) arrives from a later load, the later rows are dropped.
-- The source itself keeps several rows per (learner, content, day), so no key is set here: models aggregate first.
with unioned as (
    select code_module, code_presentation, id_student, id_site, date, sum_click, 'initial' as load_id, 1 as load_order
    from {{ source('oulad', 'studentVle') }}
    union all
    select code_module, code_presentation, id_student, id_site, date, sum_click, load_id, 2 as load_order
    from {{ source('sim', 'vle_replay_batch') }}
),
typed as (
    select
        {{ learner_key('id_student') }}                as learner_key,
        code_module || '-' || code_presentation        as cohort_code,
        try_cast(id_site as integer)                   as content_id,
        try_cast(date as integer)                      as day_offset,
        try_cast(sum_click as integer)                 as clicks,
        load_id,
        load_order
    from unioned
)
select learner_key, cohort_code, content_id, day_offset, clicks, load_id
from typed
qualify load_order = min(load_order) over (partition by learner_key, cohort_code, content_id, day_offset)
