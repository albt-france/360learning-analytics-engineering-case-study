-- 04: market context (PUBLIC DATA: CPF, Eurostat), requests log (SIMULATED), MCP evaluation summary (E7).

CREATE TABLE out_market_cpf AS
SELECT year, category AS delivery_mode, value AS training_files, ROUND(share_of_year, 4) AS share_of_year
FROM mart_market_context
WHERE source = 'Mon Compte Formation' AND year BETWEEN 2020 AND 2025
ORDER BY 1, 2;

CREATE TABLE out_market_domains_2025 AS
SELECT training_domain, training_files,
       ROUND(training_files * 1.0 / SUM(training_files) OVER (), 4) AS share
FROM stg_cpf__training_domains
WHERE year = 2025 AND training_domain IS NOT NULL
QUALIFY ROW_NUMBER() OVER (ORDER BY training_files DESC) <= 8
ORDER BY training_files DESC;

CREATE TABLE out_eurostat AS
SELECT geo, year, category AS training_type, value AS participation_pct
FROM mart_market_context
WHERE source LIKE 'Eurostat%'
ORDER BY training_type, geo;

CREATE TABLE out_requests AS
SELECT * FROM stg_sim__requests ORDER BY request_id;

CREATE TABLE out_mcp_eval AS
SELECT question_id, team, question, metric, reference_value, raw_table_value, mcp_value, raw_correct, mcp_correct,
       raw_planted_trap
FROM mcp_eval_results ORDER BY question_id;

CREATE TABLE out_mcp_eval_by_team AS
SELECT team, COUNT(*) AS questions,
       ROUND(AVG(raw_correct::INT), 3) AS raw_table_accuracy,
       ROUND(AVG(mcp_correct::INT), 3) AS mcp_accuracy
FROM mcp_eval_results GROUP BY 1
UNION ALL
SELECT 'All teams', COUNT(*), ROUND(AVG(raw_correct::INT), 3), ROUND(AVG(mcp_correct::INT), 3) FROM mcp_eval_results
ORDER BY questions DESC, team;
