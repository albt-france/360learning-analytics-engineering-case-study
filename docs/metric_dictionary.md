# Metric dictionary

Generated from `dbt/models/semantic/` by `src/metric_dictionary.py`: the same definitions feed MetricFlow, the LookML views and the MCP server. Reference values are over the whole dataset (PUBLIC DATA activity; account metrics use SIMULATED accounts and seats).

## Enrolments (`enrolments`)

- **In one sentence**: How many enrolments (one learner in one cohort). Counted once per enrolment, never after a join.
- **Formula**: count(`enrolment_key`)
- **Grain / table**: enrolment · `fct_enrolments`
- **Time dimension**: `cohort_start_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `cohort_year`, `account_id`, `plan`, `sector`, `final_result`
- **Filters built in**: none
- **Exceptions**: none
- **Owner**: Analytics Engineering
- **Reference value (all data)**: 32,593

## Active learners (`active_learners`)

- **In one sentence**: How many different learners clicked at least once in the period. Clicks made after a learner unregistered do not count.
- **Formula**: count_distinct(`case when counts_as_active then learner_key end`)
- **Grain / table**: learner x day · `fct_learner_activity_daily`
- **Time dimension**: `activity_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `account_id`, `plan`, `activity_type`
- **Filters built in**: clicks made after the learner's unregistration day are excluded
- **Exceptions**: Activity from day -25 (before the start) counts.
- **Owner**: Product analytics
- **Reference value (all data)**: 25,910

## Completion rate (`completion_rate`)

- **In one sentence**: Share of started enrolments that finished with Pass or Distinction. Learners who withdrew before day 1 are excluded; withdrawals after the start count as not completed. The only metric called completion rate.
- **Formula**: `completed_enrolments` / `started_enrolments`
- **Grain / table**: enrolment · `fct_enrolments`
- **Time dimension**: `cohort_start_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `cohort_year`, `account_id`, `plan`, `sector`, `final_result`
- **Filters built in**: denominator = started enrolments (not unregistered on or before day 0)
- **Exceptions**: 93 Withdrawn enrolments have no unregistration date: they count as started and not completed.
- **Owner**: Analytics Engineering
- **Reference value (all data)**: 52.2%

## Pass rate among assessed learners (`pass_rate_among_assessed`)

- **In one sentence**: Former Sales 'completion rate', renamed: Pass or Distinction among learners who received a result (withdrawals ignored). Not a completion rate.
- **Formula**: `completed_enrolments` / `assessed_enrolments`
- **Grain / table**: enrolment · `fct_enrolments`
- **Time dimension**: `cohort_start_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `cohort_year`, `account_id`, `plan`, `sector`, `final_result`
- **Filters built in**: denominator = enrolments with a result other than Withdrawn
- **Exceptions**: none
- **Owner**: Sales operations
- **Reference value (all data)**: 68.6%

## Pass rate excluding distinction (`pass_rate_excluding_distinction`)

- **In one sentence**: Former Customer Success 'completion rate', renamed: Pass only (Distinction excluded) among learners who received a result. Not a completion rate.
- **Formula**: `passed_without_distinction` / `assessed_enrolments`
- **Grain / table**: enrolment · `fct_enrolments`
- **Time dimension**: `cohort_start_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `cohort_year`, `account_id`, `plan`, `sector`, `final_result`
- **Filters built in**: numerator = Pass only
- **Exceptions**: none
- **Owner**: Customer Success
- **Reference value (all data)**: 55.1%

## Withdrawal rate (`withdrawal_rate`)

- **In one sentence**: Share of started enrolments that ended as Withdrawn.
- **Formula**: `withdrawn_after_start` / `started_enrolments`
- **Grain / table**: enrolment · `fct_enrolments`
- **Time dimension**: `cohort_start_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `cohort_year`, `account_id`, `plan`, `sector`, `final_result`
- **Filters built in**: numerator = Withdrawn among started enrolments
- **Exceptions**: none
- **Owner**: Analytics Engineering
- **Reference value (all data)**: 24.0%

## Average days to complete (`avg_days_to_complete`)

- **In one sentence**: For learners who completed: average number of days from the cohort start to their last assessed submission.
- **Formula**: average(`days_to_complete`)
- **Grain / table**: enrolment · `fct_enrolments`
- **Time dimension**: `cohort_start_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `cohort_year`, `account_id`, `plan`, `sector`, `final_result`
- **Filters built in**: completers only; day of the last assessed submission
- **Exceptions**: none
- **Owner**: Operations
- **Reference value (all data)**: 211.83

## Seat utilisation (`seat_utilisation`)

- **In one sentence**: Weekly active learners divided by seats purchased, averaged over the weeks of the period (SIMULATED seats).
- **Formula**: `active_learner_weeks` / `seat_weeks`
- **Grain / table**: account x week · `fct_account_weekly`
- **Time dimension**: `week_start` · **group by**: `account_id`, `plan`, `sector`, `contract_year`
- **Filters built in**: dense weeks: weeks without activity count as 0
- **Exceptions**: Seats are SIMULATED; 2015 weeks reuse 2014 seats.
- **Owner**: Customer Success
- **Reference value (all data)**: 51.4%

## Content engagement (`content_engagement`)

- **In one sentence**: Average clicks per active learner-day, by content type if grouped by activity_type.
- **Formula**: `click_count` / `active_learner_days`
- **Grain / table**: learner x day · `fct_learner_activity_daily`
- **Time dimension**: `activity_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `account_id`, `plan`, `activity_type`
- **Filters built in**: clicks and learner-days before unregistration
- **Exceptions**: none
- **Owner**: Product analytics
- **Reference value (all data)**: 22.25

## Learners at risk on day 28 (`at_risk_learners`)

- **In one sentence**: Learners still enrolled on day 28 whose clicks up to day 28 are in the bottom quarter of their cohort. Uses only what is known on day 28.
- **Formula**: sum(`case when is_at_risk_day28 then 1 else 0 end`)
- **Grain / table**: enrolment · `fct_enrolments`
- **Time dimension**: `cohort_start_date` · **group by**: `program_code`, `cohort_code`, `presentation_code`, `cohort_year`, `account_id`, `plan`, `sector`, `final_result`
- **Filters built in**: only enrolments still active on day 28; threshold computed within each cohort
- **Exceptions**: none
- **Owner**: Operations
- **Reference value (all data)**: 6,925

## Accounts at risk (`accounts_at_risk`)

- **In one sentence**: Account-weeks where active learners of the last 4 weeks fell to 20% or less of the 4 weeks before, WHILE a cohort of the account is still running. A drop after the planned end of a programme is not counted.
- **Formula**: sum(`case when is_at_risk then 1 else 0 end`)
- **Grain / table**: account x week · `fct_account_weekly`
- **Time dimension**: `week_start` · **group by**: `account_id`, `plan`, `sector`, `contract_year`
- **Filters built in**: at least 10 active learner-weeks in the previous 4 weeks; a cohort must be running
- **Exceptions**: A drop after the planned end of a programme is not counted (ACC17, F1).
- **Owner**: Customer Success
- **Reference value (all data)**: 0
