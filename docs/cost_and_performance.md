# Cost and performance (event E6)

## The problem
The legacy "weekly active learners" tile (`dbt/models/legacy/legacy_product_dashboard.sql`) recomputes its numbers
from the raw click file on **every load**.

## Measured (local DuckDB, median of 3 runs, `src/benchmark_cost.py`, `sql/cost_explain.sql`)
| Query | Rows read (EXPLAIN ANALYZE) | Median time |
|---|---|---|
| Legacy tile on the raw click file | 10,655,280 | 0.693 s |
| Same question on the incremental activity fact | 5,404,406 | 0.186 s |
| Same question on the weekly account table | 7,632 | 0.001 s |

The weekly account table reads **99.9% fewer rows** than the legacy tile (x1,396). Timings depend on the machine; the
row counts do not.

## What changed
| Layer | Materialisation | Why |
|---|---|---|
| staging | view | thin casts and renames; no storage; always fresh |
| intermediate | view | logic shared by several marts |
| marts | table | what BI and the MCP server read: stable and fast |
| `fct_learner_activity_daily` | **incremental** (`delete+insert` on `activity_key`, last 7 days reprocessed) | the largest table (5.4M rows): a daily run touches a few thousand rows instead of rebuilding everything |
| `fct_account_weekly` | table (7,632 rows) | pre-aggregated: dashboards and alerts read it in milliseconds |

## On Snowflake (HYPOTHETICAL, not measured)
- Snowflake bills warehouse time per second (with a 60-second minimum each time a warehouse resumes). Reading a few
  thousand rows from a small table instead of scanning a large one shortens queries and lets an XS warehouse suspend sooner.
- No credit figure is given here: it depends on warehouse size, caching, auto-suspend and how often the tile is
  loaded. The method to measure it would be `QUERY_HISTORY` (bytes scanned, execution time) before and after, per dashboard.
- Other levers to check with the data engineers: clustering of the activity fact on date, result cache for dashboards,
  separate warehouses for BI and transformations, `dbt` incremental models with `merge` on Snowflake.
