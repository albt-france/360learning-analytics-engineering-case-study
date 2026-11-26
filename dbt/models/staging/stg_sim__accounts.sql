-- SIMULATED: fictional customer accounts.
select
    account_id,
    sector,
    plan,
    cast(contract_start as date)           as contract_start_date,
    cast(renewal_date as date)             as renewal_date,
    cast(arr_eur_hypothetical as integer)  as arr_eur_hypothetical
from {{ source('sim', 'accounts') }}
