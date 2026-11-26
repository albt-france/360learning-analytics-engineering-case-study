-- E6: the activity fact is incremental and much smaller than the raw click file; the weekly account table that
-- dashboards read is tiny. (Timings with EXPLAIN ANALYZE: sql/06_cost_explain.sql, docs/cost_and_performance.md.)
{% set mat = [] %}
{% if execute %}
  {% for n in graph.nodes.values() if n.name == 'fct_learner_activity_daily' %}{% do mat.append(n.config.materialized) %}{% endfor %}
{% endif %}
select 'fct_learner_activity_daily is not incremental' as failure where '{{ mat[0] if mat else "" }}' <> 'incremental'
union all
select 'activity fact not smaller than 60% of the raw rows'
where (select count(*) from {{ ref('fct_learner_activity_daily') }}) > 0.6 * (select count(*) from {{ source('oulad', 'studentVle') }})
union all
select 'weekly account table is not small' where (select count(*) from {{ ref('fct_account_weekly') }}) > 10000
