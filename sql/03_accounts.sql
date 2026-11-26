-- 03: SIMULATED accounts. Seat utilisation and Simpson's paradox (E4), utilisation before renewal (R02),
-- legacy vs governed account alerts and the ACC17 false alarm (E8 / F1).

CREATE TABLE out_seat_utilisation_plan_year AS
SELECT COALESCE(plan, 'All plans') AS plan, contract_year,
       ROUND(SUM(active_learners) * 1.0 / SUM(seats), 4) AS seat_utilisation,
       SUM(seats) / COUNT(DISTINCT week_start) AS avg_seats,
       ROUND(SUM(seats) * 1.0 / SUM(SUM(seats)) OVER (PARTITION BY contract_year, GROUPING(plan)), 4) AS seat_share
FROM fct_account_weekly
WHERE contract_year IN (2013, 2014)
GROUP BY GROUPING SETS ((plan, contract_year), (contract_year))
ORDER BY 1, 2;

-- R02: utilisation in the 13 weeks before each account's renewal date.
CREATE TABLE out_renewal_utilisation AS
SELECT account_id, plan, MAX(renewal_date) AS renewal_date,
       ROUND(SUM(active_learners) * 1.0 / SUM(seats), 4) AS utilisation_13w_before_renewal,
       MAX(seats) AS seats
FROM fct_account_weekly
WHERE week_start BETWEEN renewal_date - INTERVAL 91 DAY AND renewal_date - INTERVAL 1 DAY
GROUP BY 1, 2
ORDER BY utilisation_13w_before_renewal;

CREATE TABLE out_alerts AS
SELECT account_id, week_start, active_last_4w, active_prev_4w, running_cohorts, naive_drop_flag, is_at_risk
FROM fct_account_weekly
WHERE naive_drop_flag OR is_at_risk
ORDER BY account_id, week_start;

CREATE TABLE out_acc17_weekly AS
SELECT week_start, active_learners, running_cohorts, naive_drop_flag, is_at_risk
FROM fct_account_weekly
WHERE account_id = 'ACC17' AND week_start BETWEEN DATE '2014-01-06' AND DATE '2014-12-29'
ORDER BY 1;
