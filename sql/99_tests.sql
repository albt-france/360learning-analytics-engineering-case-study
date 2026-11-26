-- 99_tests.sql: every dbt test (generic and singular, loaded by src/run_sql.py from dbt's run_results.json into
-- `dbt_results`) plus cross-checks on the exported outputs. src/run_sql.py fails if any test has passed = false.
-- Naming: E1..E8 = the 8 simulated events (dbt singular tests e1_..e8_), F1 = the false signal is NOT escalated,
-- K = keys and grain (dbt generic tests), X = cross-checks between outputs.
CREATE OR REPLACE TABLE tests AS
SELECT test, passed, detail FROM dbt_results
UNION ALL
SELECT 'X01 governed weekly actives never exceed the legacy count',
       COUNT(*) FILTER (WHERE active_learners > legacy_active_learners) = 0,
       MAX(legacy_overcount) || ' max weekly over-count in the legacy tile' FROM out_weekly_active
UNION ALL
SELECT 'X02 funnel is monotonic',
       BOOL_AND(enrolments <= prev), MIN(enrolments) || ' completed'
FROM (SELECT enrolments, LAG(enrolments, 1, 1e12) OVER (ORDER BY step_order) AS prev FROM out_funnel)
UNION ALL
SELECT 'X03 the 25 evaluation questions are all answered', COUNT(*) = 25, COUNT(*) || ' questions' FROM out_mcp_eval
UNION ALL
SELECT 'X04 CPF 2025 shares sum to 100%', ABS(SUM(share_of_year) - 1) < 0.001, SUM(share_of_year) || '' FROM out_market_cpf WHERE year = 2025
;
