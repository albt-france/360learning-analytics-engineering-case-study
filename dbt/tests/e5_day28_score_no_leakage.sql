-- E5: the governed at-risk flag only uses clicks up to day 28, and the leaky full-presentation score is measured
-- as clearly "too good" (AUC gap of at least 0.05 on real OULAD data).
with check_sum as (
    select
        (select sum(clicks_to_day28) from {{ ref('fct_enrolments') }}) as flag_input,
        (select sum(clicks) from {{ ref('fct_learner_activity_daily') }} where day_offset <= 28) as recomputed
),
auc as (
    select max(auc) filter (where variant = 'leaky_full_presentation') as leaky,
           max(auc) filter (where variant = 'day28_only') as honest
    from {{ ref('rpt_at_risk_score_evaluation') }}
)
select 'day-28 input uses later activity' as failure from check_sum where flag_input <> recomputed
union all
select 'leakage not measured' from auc where leaky - honest < 0.05
