-- PUBLIC DATA: Mon Compte Formation files by year and delivery mode (rows already aggregated on the server).
select
    cast(year as integer)          as year,
    case delivery_mode when 'A distance' then 'Remote' when 'Mixte' then 'Blended' else 'In person' end as delivery_mode,
    cast(files as bigint)          as training_files,
    cast(amount_eur as bigint)     as amount_eur
from {{ source('public', 'cpf_by_year_mode') }}
