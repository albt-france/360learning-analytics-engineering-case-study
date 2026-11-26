-- E4 (SIMULATED accounts): seat utilisation rises in total from 2013 to 2014 but falls inside every plan,
-- because the seat mix moves to Enterprise (Simpson's paradox). The test passes only if all three facts hold.
with u as (
    select coalesce(plan, 'ALL') as plan, contract_year,
           sum(active_learners) * 1.0 / sum(seats) as utilisation, sum(seats) as seats
    from {{ ref('fct_account_weekly') }}
    where contract_year in (2013, 2014)
    group by grouping sets ((plan, contract_year), (contract_year))
),
p as (
    select plan,
           max(utilisation) filter (where contract_year = 2013) as u13,
           max(utilisation) filter (where contract_year = 2014) as u14
    from u group by plan
),
mix as (
    select contract_year,
           sum(seats) filter (where plan = 'Enterprise') * 1.0 / sum(seats) filter (where plan <> 'ALL') as ent_share
    from u group by contract_year
)
select 'total did not rise' as failure from p where plan = 'ALL' and u14 <= u13
union all
select 'plan ' || plan || ' did not fall' from p where plan <> 'ALL' and u14 >= u13
union all
select 'mix did not move to Enterprise'
where (select ent_share from mix where contract_year = 2014) <= (select ent_share from mix where contract_year = 2013)
