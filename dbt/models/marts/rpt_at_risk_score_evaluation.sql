-- Event E5: how well does a "low clicks" score separate learners who will not complete?
-- Population: enrolments started and still enrolled on day 28 (the day the score is used).
--   leaky_full_presentation: clicks over the WHOLE presentation (includes the future: looks great, unusable)
--   day28_only:              clicks up to day 28 (what is known when the team must act)
-- AUC by the rank-sum formula (ties get their average rank). PUBLIC DATA (OULAD).
with pop as (
    select not is_completed as y, total_clicks, clicks_to_day28, is_at_risk_day28
    from {{ ref('fct_enrolments') }}
    where is_started and is_enrolled_at_day28
),
scored as (
    select 'leaky_full_presentation' as variant, y, -total_clicks as score from pop
    union all
    select 'day28_only', y, -clicks_to_day28 from pop
),
ranked as (
    select variant, y,
           rank() over (partition by variant order by score) + (count(*) over (partition by variant, score) - 1) / 2.0 as r
    from scored
)
select
    variant,
    count(*)                                            as population,
    count(*) filter (where y)                           as not_completed,
    (sum(r) filter (where y) - count(*) filter (where y) * (count(*) filter (where y) + 1) / 2.0)
        / (count(*) filter (where y) * count(*) filter (where not y))  as auc,
    (select avg(case when y then 1.0 else 0 end) from pop where is_at_risk_day28) as flagged_not_completed_share,
    (select avg(case when y then 1.0 else 0 end) from pop)                         as base_not_completed_share
from ranked
group by variant
