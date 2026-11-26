# Contributing

## Branches and reviews
- `main` is protected: every change goes through a pull request with one reviewer (the metric owner for any metric change).
- Branch names: `feat/<topic>`, `fix/<topic>`, `docs/<topic>`.
- Small pull requests: one model or one metric at a time.

## Before asking for a review
1. `cd dbt; dbt build --profiles-dir .` is green (models and tests).
2. New model: description on the model and on **every** column; grain written in the description; `unique` + `not_null`
   on its key; `relationships` on its foreign keys.
3. New metric: added in `dbt/models/semantic/metrics.yml` with a one-sentence description for a non-technical reader,
   an owner (`meta.owner`), then `python src/metric_dictionary.py` and, if exposed in BI, the LookML measure with the
   same description (`python tests/test_lookml.py`).
4. Changed definition: the pull request says which dashboards and which MCP answers change, with before / after values.
5. `python tests/eval_mcp.py` still gives 25/25.

## Conventions
- Layers: `stg_<source>__<entity>` (views), `int_<topic>` (views), `dim_` / `fct_` / `mart_` (tables), `rpt_` (report tables).
- `ref()` and `source()` everywhere, never a hard-coded table name.
- SQL: lower-case keywords in models, CTEs named after what they hold, `group by all` only after the select list is final.
- Never select `*` from a source: list the columns (privacy and stability).
- Secrets never in the repository: `profiles.yml` holds no password; Snowflake credentials come from environment variables.
