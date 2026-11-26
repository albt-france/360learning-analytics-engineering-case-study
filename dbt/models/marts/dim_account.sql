-- SIMULATED: one row per fictional customer account, with 2014 seats and number of mapped learners.
with a as (
    select * from {{ ref('stg_sim__accounts') }}
),
s as (
    select account_id, seats_purchased as seats_2014
    from {{ ref('stg_sim__account_seats') }} where contract_year = 2014
),
m as (
    select account_id, count(*) as mapped_learners from {{ ref('stg_sim__learner_account_map') }} group by all
)
select
    a.account_id,
    a.sector,
    a.plan,
    a.contract_start_date,
    a.renewal_date,
    a.arr_eur_hypothetical,
    s.seats_2014,
    coalesce(m.mapped_learners, 0) as mapped_learners
from a
left join s using (account_id)
left join m using (account_id)
