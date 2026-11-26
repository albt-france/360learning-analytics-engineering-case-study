-- 02: one completion definition (E1), completion by programme, day-28 risk score without leakage (E5).

-- E1: the three legacy tiles and the governed metric, with the two renamed metrics.
CREATE TABLE out_completion_definitions AS
SELECT * FROM (
    SELECT 1 AS ord, 'Legacy Product tile' AS definition, 'completers / all enrolments' AS formula,
           (SELECT MAX(completion_rate_product) FROM legacy_product_dashboard) AS value, 'retired' AS status
    UNION ALL SELECT 2, 'Legacy Customer Success tile', 'Pass / not withdrawn (Distinction excluded)',
           (SELECT completion_rate_cs FROM legacy_cs_dashboard), 'renamed pass_rate_excluding_distinction'
    UNION ALL SELECT 3, 'Legacy Sales tile', '(Pass + Distinction) / not withdrawn',
           (SELECT completion_rate_sales FROM legacy_sales_dashboard), 'renamed pass_rate_among_assessed'
    UNION ALL SELECT 4, 'Governed completion_rate', '(Pass + Distinction) / started enrolments',
           (SELECT SUM(is_completed::INT) * 1.0 / SUM(is_started::INT) FROM fct_enrolments), 'single source of truth'
)
ORDER BY ord;

CREATE TABLE out_completion_by_program AS
SELECT program_code,
       COUNT(*) FILTER (WHERE is_started) AS started,
       ROUND(SUM(is_completed::INT) * 1.0 / SUM(is_started::INT), 4) AS completion_rate,
       ROUND(SUM(is_withdrawn_after_start::INT) * 1.0 / SUM(is_started::INT), 4) AS withdrawal_rate,
       ROUND(AVG(days_to_complete), 1) AS avg_days_to_complete
FROM fct_enrolments
GROUP BY 1 ORDER BY 1;

CREATE TABLE out_completion_by_cohort AS
SELECT presentation_code, program_code,
       ROUND(SUM(is_completed::INT) * 1.0 / SUM(is_started::INT), 4) AS completion_rate,
       COUNT(*) FILTER (WHERE is_started) AS started
FROM fct_enrolments GROUP BY ALL ORDER BY 1, 2;

-- E5: leaky vs day-28 score (AUC) and what the day-28 flag catches.
CREATE TABLE out_at_risk_eval AS
SELECT variant, population, not_completed, ROUND(auc, 3) AS auc,
       ROUND(flagged_not_completed_share, 3) AS flagged_not_completed_share,
       ROUND(base_not_completed_share, 3) AS base_not_completed_share
FROM rpt_at_risk_score_evaluation ORDER BY variant DESC;

-- Day-28 clicks quartile vs outcome (population: started and still enrolled on day 28).
CREATE TABLE out_day28_quartiles AS
WITH p AS (
    SELECT NTILE(4) OVER (PARTITION BY cohort_code ORDER BY clicks_to_day28, enrolment_key) AS quartile, is_completed
    FROM fct_enrolments WHERE is_started AND is_enrolled_at_day28
)
SELECT quartile, COUNT(*) AS enrolments, ROUND(AVG(is_completed::INT), 4) AS completion_rate
FROM p GROUP BY 1 ORDER BY 1;

-- E3: enrolments at the right grain vs the legacy Sales tile (joined to submissions before counting).
CREATE TABLE out_fanout AS
SELECT (SELECT COUNT(*) FROM fct_enrolments) AS governed_enrolments,
       (SELECT enrolments FROM legacy_sales_dashboard) AS legacy_enrolments;
