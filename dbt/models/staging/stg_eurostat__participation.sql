-- PUBLIC DATA: Eurostat Adult Education Survey 2022, participation rate of 25-64 year olds (%).
select
    geo,
    cast(year as integer)          as year,
    training_type,
    cast(value_pct as double)      as participation_pct
from {{ source('public', 'eurostat_aes_participation') }}
