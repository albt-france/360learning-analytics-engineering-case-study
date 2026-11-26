-- Grain: account x week (dense: weeks without activity are kept with 0). SIMULATED accounts, PUBLIC activity.
-- naive_drop_flag: active learners of the last 4 weeks <= 20% of the 4 weeks before (the legacy alert rule).
-- is_at_risk (governed, metric accounts_at_risk): the same drop, but ONLY while at least one cohort of the account is
-- still running. A drop after the planned end of a programme is not a churn signal (false alarm F1).
with weeks as (
    select distinct week_start from {{ ref('dim_date') }}
    where week_start between date '2013-01-07' and date '2015-06-22'
),
acc as (
    select * from {{ ref('dim_account') }}
),
grid as (
    select acc.account_id, acc.plan, acc.sector, acc.renewal_date, w.week_start, year(w.week_start) as contract_year
    from acc cross join weeks w
    where w.week_start + 6 >= acc.contract_start_date
),
seats as (
    select account_id, contract_year, seats_purchased from {{ ref('stg_sim__account_seats') }}
),
act as (
    select account_id, cast(date_trunc('week', activity_date) as date) as week_start,
           count(distinct learner_key) filter (where counts_as_active) as active_learners
    from {{ ref('fct_learner_activity_daily') }}
    group by all
),
running as (
    select g.account_id, g.week_start, count(distinct e.cohort_code) as running_cohorts
    from grid g
    join {{ ref('fct_enrolments') }} e
      on e.account_id = g.account_id and e.is_started
     and e.cohort_start_date <= g.week_start + 6 and e.cohort_end_date >= g.week_start
    group by all
),
base as (
    select
        g.account_id || '-' || cast(g.week_start as varchar)  as account_week_key,
        g.account_id, g.plan, g.sector, g.renewal_date, g.week_start, g.contract_year,
        s.seats_purchased                                        as seats,
        coalesce(act.active_learners, 0)                         as active_learners,
        coalesce(r.running_cohorts, 0)                           as running_cohorts
    from grid g
    join seats s on s.account_id = g.account_id and s.contract_year = g.contract_year
    left join act on act.account_id = g.account_id and act.week_start = g.week_start
    left join running r on r.account_id = g.account_id and r.week_start = g.week_start
),
windows as (
    select *,
        sum(active_learners) over (partition by account_id order by week_start rows between 3 preceding and current row) as active_last_4w,
        sum(active_learners) over (partition by account_id order by week_start rows between 7 preceding and 4 preceding) as active_prev_4w
    from base
)
select
    *,
    coalesce(active_prev_4w >= 10 and active_last_4w <= 0.2 * active_prev_4w, false)                         as naive_drop_flag,
    coalesce(active_prev_4w >= 10 and active_last_4w <= 0.2 * active_prev_4w, false) and running_cohorts > 0 as is_at_risk
from windows
