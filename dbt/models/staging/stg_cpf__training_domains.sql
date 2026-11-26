-- PUBLIC DATA: Mon Compte Formation files by year and training domain (NSF).
select
    cast(year as integer)    as year,
    training_domain,
    cast(files as bigint)    as training_files
from {{ source('public', 'cpf_by_year_domain') }}
