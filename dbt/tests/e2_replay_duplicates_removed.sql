-- E2: a pipeline replay re-sent one week of click rows for one account. The replay is located (exactly one
-- account-week) and staging drops every replayed row: staging has the same row count as the initial load.
with replay as (
    select r.*, {{ learner_key('r.id_student') }} as learner_key,
           cast(date_trunc('week', {{ cohort_start('r.code_presentation') }} + try_cast(r.date as integer)) as date) as week_start
    from {{ source('sim', 'vle_replay_batch') }} r
),
located as (
    select m.account_id, replay.week_start, count(*) as n
    from replay join {{ ref('stg_sim__learner_account_map') }} m using (learner_key)
    group by all
),
counts as (
    select
        (select count(*) from {{ source('oulad', 'studentVle') }})                      as initial_rows,
        (select count(*) from replay)                                                   as replay_rows,
        (select count(*) from {{ ref('stg_oulad__clicks') }})                           as staged_rows,
        (select count(*) from {{ ref('stg_oulad__clicks') }} where load_id <> 'initial') as replay_rows_kept
)
select 'replay not removed' as failure from counts
where staged_rows <> initial_rows or replay_rows_kept <> 0 or replay_rows = 0
union all
select 'replay not located in exactly one account-week' where (select count(*) from located) <> 1
