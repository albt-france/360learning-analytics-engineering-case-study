# Requests log (SIMULATED requests, real answers)

Ten requests from business teams (roles only), rewritten as testable requirements, with the answer delivered.

| ID | Requester | Request | Testable requirement | Answer delivered | Hours |
|---|---|---|---|---|---|
| R01 | Product manager | How many learners are active each week, and is it growing? | `active_learners` by week; a learner counts until the day they unregister | weekly series in the dashboard (tab 1); legacy tile over-counted by up to 437 learners a week | 3.0 |
| R02 | CSM lead | Seat utilisation per account in the 90 days before renewal | `seat_utilisation` per account over the 13 weeks before `renewal_date` | `data/output/renewal_utilisation.csv`, dashboard tab 3 | 4.5 |
| R03 | Operations manager | Completion rate per programme, one number we can all quote | one `completion_rate` (started enrolments); test fails if a second one appears | 52.2% overall; per programme in `completion_by_program.csv` | 2.5 |
| R04 | Sales lead | Which accounts are at risk of not renewing? | `accounts_at_risk`: drop of 80% or more over 4 weeks while a cohort runs | none over 2013-2015 under the governed rule; low pre-renewal utilisation listed instead (R02) | 4.0 |
| R05 | Data engineer | Why does the legacy engagement dashboard cost so much to load? | rows read and time per load, before and after | 10,655,280 rows -> 7,632 rows (99.9% fewer), `docs/cost_and_performance.md` | 3.5 |
| R06 | Product manager | Which content types drive engagement? | `content_engagement` by `activity_type` | dashboard tab 2 and MCP `query_metric` | 2.0 |
| R07 | CSM lead | Why do the CS and Product completion numbers differ? | list each formula with its value | three formulas: 47.2%, 55.1%, 68.6%; two renamed | 2.0 |
| R08 | Head of Customer Success | Can my team ask these questions to an AI assistant safely? | answers through governed metrics equal the reference on a fixed question set | MCP server: 25/25 vs 8/25 for raw-table SQL | 6.0 |
| R09 | Operations manager | Which learners need a nudge in the first month? | flag on day 28 using only data known on day 28 | `at_risk_learners` (6,925 flagged); AUC 0.66, not the leaky 0.83 | 3.0 |
| R10 | Sales lead | Alert: ACC17 active learners -100% week of 2014-10-20. Churn? | an alert must not fire after a planned programme end | not churn: its only cohort BBB-2014B ended on 23 Sep 2014; governed alert silent (test `f1_`). Renewal call suggested: 0% of seats used in the 13 weeks before its January 2015 renewal | 1.0 |
