{#- Hash of the OULAD learner id. OULAD ids are already pseudonymised; we hash again so that no source id
    leaves the staging layer. The same expression is used by src/simulate_accounts.py. -#}
{% macro learner_key(col) -%}
substr(md5('oulad:' || {{ col }}), 1, 16)
{%- endmacro %}

{#- Calendar start of an OULAD presentation. ASSUMPTION (docs/assumptions.md): the OULAD documentation says
    presentation "B" starts in February and "J" in October; we use the 1st of the month. -#}
{% macro cohort_start(pres) -%}
cast(substr({{ pres }}, 1, 4) || case right({{ pres }}, 1) when 'B' then '-02-01' else '-10-01' end as date)
{%- endmacro %}

{#- dbt-duckdb on Windows: keep schema names simple (no custom schema prefixing). -#}
{% macro generate_schema_name(custom_schema_name, node) -%}
{{ custom_schema_name or target.schema }}
{%- endmacro %}
