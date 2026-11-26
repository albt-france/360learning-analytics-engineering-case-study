-- E6: cost of the "weekly active learners" tile, before and after. Run by src/benchmark_cost.py with
-- EXPLAIN ANALYZE (rows read, wall time). Not numbered: src/run_sql.py does not run it.

-- query: legacy (reads the raw click file on every load)
SELECT * FROM legacy_product_dashboard ORDER BY week_start;

-- query: governed (incremental activity fact)
SELECT CAST(date_trunc('week', activity_date) AS DATE) AS week_start,
       COUNT(DISTINCT learner_key) FILTER (WHERE counts_as_active) AS active_learners
FROM fct_learner_activity_daily GROUP BY 1 ORDER BY 1;

-- query: governed (weekly account table read by dashboards and the MCP server)
SELECT week_start, SUM(active_learners) AS active_learners FROM fct_account_weekly GROUP BY 1 ORDER BY 1;
