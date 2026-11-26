-- One row per OULAD module presentation = one cohort of a programme (modelling assumption, docs/assumptions.md).
select
    code_module                                        as program_code,
    code_presentation                                  as presentation_code,
    code_module || '-' || code_presentation            as cohort_code,
    cast(substr(code_presentation, 1, 4) as integer)   as cohort_year,
    try_cast(module_presentation_length as integer)    as length_days,
    {{ cohort_start('code_presentation') }}            as cohort_start_date,
    {{ cohort_start('code_presentation') }} + try_cast(module_presentation_length as integer) as cohort_end_date
from {{ source('oulad', 'courses') }}
