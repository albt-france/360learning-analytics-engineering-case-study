-- SIMULATED: each hashed learner belongs to one account.
select cast(learner_key as varchar) as learner_key, account_id
from {{ source('sim', 'learner_account_map') }}
