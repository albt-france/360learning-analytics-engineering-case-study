-- LEGACY (SIMULATED history): the Product team's engagement tile, rebuilt only to compare with the governed models.
-- Known defects (docs/data_issues_log.md):
--   * reads the raw click file (10.66M rows) on every dashboard load (E6);
--   * counts a learner as active even after they unregistered (E7 trap);
--   * "completion rate" = completers / ALL enrolments, withdrawals before the start included (E1).
with raw as (
    select code_presentation, id_student, try_cast(date as integer) as d
    from {{ source('oulad', 'studentVle') }}
),
info as (
    select final_result from {{ source('oulad', 'studentInfo') }}
)
select
    cast(date_trunc('week', {{ cohort_start('code_presentation') }} + d) as date) as week_start,
    count(distinct id_student)                                                   as weekly_active_learners,
    (select avg(case when final_result in ('Pass', 'Distinction') then 1.0 else 0 end) from info) as completion_rate_product
from raw
group by 1
