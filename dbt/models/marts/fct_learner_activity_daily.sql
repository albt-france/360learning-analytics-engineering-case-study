{{ config(materialized='incremental', unique_key='activity_key', incremental_strategy='delete+insert') }}
-- Grain: learner x cohort x day x content type. Incremental (event E6): a daily run only reprocesses the last 7 days
-- instead of re-reading every click row. Dashboards read this table or fct_account_weekly, never the raw click file.
with act as (
    select * from {{ ref('int_learner_daily_activity') }}
    {% if is_incremental() %}
    where activity_date > (select max(activity_date) - interval 7 day from {{ this }})
    {% endif %}
),
m as (
    select * from {{ ref('stg_sim__learner_account_map') }}
),
a as (
    select account_id, plan from {{ ref('dim_account') }}
)
select
    act.activity_key,
    act.learner_key,
    act.learner_key || '|' || cast(act.activity_date as varchar) as learner_day_key,
    m.account_id,
    a.plan,
    act.program_code,
    act.cohort_code,
    act.presentation_code,
    act.activity_date,
    act.day_offset,
    act.activity_type,
    act.counts_as_active,
    act.clicks,
    act.content_items
from act
left join m using (learner_key)
left join a using (account_id)
