-- One row per programme (OULAD module, by modelling assumption).
select
    program_code,
    count(*)                    as n_cohorts,
    min(cohort_start_date)      as first_cohort_start,
    max(cohort_end_date)        as last_cohort_end
from {{ ref('stg_oulad__cohorts') }}
group by all
