-- Daily time spine required by the semantic layer (MetricFlow).
select date_day from {{ ref('dim_date') }}
