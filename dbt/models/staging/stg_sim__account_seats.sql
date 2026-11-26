-- SIMULATED: seats purchased per account and contract year.
select
    account_id || '-' || cast(contract_year as varchar) as account_year_key,
    account_id,
    cast(contract_year as integer)   as contract_year,
    cast(seats_purchased as integer) as seats_purchased
from {{ source('sim', 'account_seats') }}
