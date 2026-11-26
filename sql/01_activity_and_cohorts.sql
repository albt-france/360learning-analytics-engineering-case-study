-- 01: weekly active learners (governed vs legacy), cohort retention, learning funnel. PUBLIC DATA (OULAD).
-- Reads the dbt marts (attached read-only as `learning`); writes out_* tables exported to data/output/.

-- Weekly active learners: governed definition (withdrawn learners stop counting) vs the legacy Product tile.
CREATE TABLE out_weekly_active AS
WITH gov AS (
    SELECT week_start, SUM(active_learners) AS active_learners          -- a learner belongs to one account
    FROM fct_account_weekly GROUP BY 1
),
leg AS (
    SELECT week_start, weekly_active_learners AS legacy_active_learners FROM legacy_product_dashboard
),
hol AS (
    SELECT DISTINCT week_start, is_holiday_week FROM dim_date
)
SELECT g.week_start, g.active_learners, l.legacy_active_learners,
       l.legacy_active_learners - g.active_learners AS legacy_overcount, h.is_holiday_week
FROM gov g
LEFT JOIN leg l USING (week_start)
LEFT JOIN hol h USING (week_start)
ORDER BY 1;

-- Cohort retention: share of started enrolments active in each week since the cohort start (window functions).
CREATE TABLE out_cohort_retention AS
WITH base AS (
    SELECT presentation_code, COUNT(*) AS started
    FROM fct_enrolments WHERE is_started GROUP BY 1
),
act AS (
    SELECT a.presentation_code, CAST(FLOOR(a.day_offset / 7) AS INTEGER) AS week_since_start,
           COUNT(DISTINCT a.learner_key || a.cohort_code) AS active_enrolments
    FROM fct_learner_activity_daily a
    WHERE a.counts_as_active AND a.day_offset >= 0
    GROUP BY ALL
)
SELECT act.presentation_code, act.week_since_start, act.active_enrolments, base.started,
       ROUND(act.active_enrolments * 1.0 / base.started, 4) AS retention,
       ROUND(act.active_enrolments * 1.0 / FIRST_VALUE(act.active_enrolments) OVER (
           PARTITION BY act.presentation_code ORDER BY act.week_since_start), 4) AS retention_vs_week0
FROM act JOIN base USING (presentation_code)
WHERE act.week_since_start <= 38
ORDER BY 1, 2;

-- Funnel: enrolled -> started -> active in the first 28 days -> submitted an assessment -> completed.
CREATE TABLE out_funnel AS
WITH e AS (SELECT * FROM fct_enrolments),
sub AS (SELECT DISTINCT learner_key, cohort_code FROM fct_assessments)
SELECT * FROM (
    SELECT 1 AS step_order, 'Enrolled' AS step, COUNT(*) AS enrolments FROM e
    UNION ALL SELECT 2, 'Started (not withdrawn by day 0)', COUNT(*) FILTER (WHERE is_started) FROM e
    UNION ALL SELECT 3, 'Active in the first 28 days', COUNT(*) FILTER (WHERE is_started AND clicks_to_day28 > 0) FROM e
    UNION ALL SELECT 4, 'Submitted an assessment', COUNT(*) FROM e JOIN sub USING (learner_key, cohort_code) WHERE e.is_started
    UNION ALL SELECT 5, 'Completed (Pass or Distinction)', COUNT(*) FILTER (WHERE is_completed) FROM e
)
ORDER BY step_order;
