-- One row per cohort (OULAD presentation of a module).
select
    cohort_code,
    program_code,
    presentation_code,
    cohort_year,
    length_days,
    cohort_start_date,
    cohort_end_date
from {{ ref('stg_oulad__cohorts') }}
