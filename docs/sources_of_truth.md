# Sources of truth: which table for which question

One page for Product, Operations, Customer Success and Sales. Use the **metric** when it exists (BI explore or MCP
server); use the **table** only to build something new, and ask Analytics Engineering to add the metric.

| Team | Question | Metric (semantic layer) | Table (grain) | Do not use |
|---|---|---|---|---|
| Product | How many learners are active this week / month? | `active_learners` | `fct_learner_activity_daily` (learner x cohort x day x content type) | the raw click file; the legacy engagement tile (counts withdrawn learners) |
| Product | Which content types engage learners? | `content_engagement` by `activity_type` | `fct_learner_activity_daily` | clicks per raw row |
| Operations | Did learners complete? | `completion_rate` | `fct_enrolments` (enrolment) | the old Product, CS or Sales "completion" tiles |
| Operations | How many withdraw? | `withdrawal_rate` | `fct_enrolments` | share of Withdrawn over all enrolments |
| Operations | Who needs a nudge in the first month? | `at_risk_learners` | `fct_enrolments.is_at_risk_day28` | any score using clicks after day 28 |
| Operations | How long does it take to complete? | `avg_days_to_complete` | `fct_enrolments` | average over all submissions |
| Customer Success | Are seats used before renewal? | `seat_utilisation` by `account_id` | `fct_account_weekly` (account x week) | yearly distinct learners / seats |
| Customer Success, Sales | Which accounts need a call? | `accounts_at_risk` | `fct_account_weekly.is_at_risk` | `naive_drop_flag` (ignores planned programme ends) |
| Sales | How many enrolments does an account have? | `enrolments` by `account_id` | `fct_enrolments` | any count after a join to clicks or submissions |
| All | Labels and filters | n/a | `dim_account`, `dim_cohort`, `dim_program`, `dim_content`, `dim_date` | |
| Leadership | Training market context | n/a | `mart_market_context` (PUBLIC DATA) | as evidence of any company's performance |

Rules of thumb
1. A number shown to more than one team comes from a metric, never from a hand-written query.
2. A metric has one owner (see `docs/metric_dictionary.md`). Changing its definition is a pull request reviewed by the owner.
3. If two teams need different formulas, both exist under **different names**.
