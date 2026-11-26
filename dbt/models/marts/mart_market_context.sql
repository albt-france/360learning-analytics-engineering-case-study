-- PUBLIC DATA: French training market context (CPF) and adult participation in training (Eurostat). Context only:
-- no causal link with any company's activity is claimed.
with cpf as (
    select year, delivery_mode, training_files,
           training_files * 1.0 / sum(training_files) over (partition by year) as share_of_year
    from {{ ref('stg_cpf__training_files') }}
)
select 'Mon Compte Formation' as source, year, 'FR' as geo, 'delivery_mode' as breakdown, delivery_mode as category,
       training_files as value, 'training files' as unit, share_of_year
from cpf
union all
select 'Eurostat AES trng_aes_100', year, geo, 'training_type', training_type, participation_pct, '% of 25-64 year olds', null
from {{ ref('stg_eurostat__participation') }}
