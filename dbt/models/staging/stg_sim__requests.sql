-- SIMULATED: ten requests from business teams (roles only).
select
    request_id,
    requester_role,
    question,
    cast(due_days as integer)    as due_days,
    status,
    cast(hours_spent as double)  as hours_spent
from {{ source('sim', 'requests') }}
