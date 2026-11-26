-- E1: the three legacy "completion rate" tiles disagree by more than 10 points (the problem is found), and the
-- semantic layer exposes ONE metric called completion_rate; the other two definitions exist only under new names.
{% set metric_names = [] %}
{% if execute %}
  {% for m in graph.metrics.values() %}{% do metric_names.append(m.name) %}{% endfor %}
{% endif %}
with v as (
    select
        (select max(completion_rate_product) from {{ ref('legacy_product_dashboard') }}) as p,
        (select completion_rate_cs from {{ ref('legacy_cs_dashboard') }})                as c,
        (select completion_rate_sales from {{ ref('legacy_sales_dashboard') }})          as s
)
select 'legacy definitions do not disagree' as failure from v where greatest(p, c, s) - least(p, c, s) <= 0.10
union all
select 'semantic layer: completion_rate missing or legacy names not renamed'
where not ({{ 'true' if ('completion_rate' in metric_names and 'pass_rate_among_assessed' in metric_names
                         and 'pass_rate_excluding_distinction' in metric_names) else 'false' }})
