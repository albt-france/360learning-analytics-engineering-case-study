# BI mapping: the same metrics in Looker, Metabase or Omni

The semantic layer (`dbt/models/semantic/`) is the source. Each BI tool reuses it; descriptions are copied word for word.

| Metric | Looker (this repo, `lookml/`) | Metabase | Omni |
|---|---|---|---|
| `active_learners` | `learner_activity.active_learners` (count_distinct with the active filter) | Metric on `fct_learner_activity_daily`: distinct `learner_key` where `counts_as_active` | topic on `fct_learner_activity_daily`, measure `count_distinct` + filter |
| `completion_rate` | `enrolments.completion_rate` (ratio of two hidden sums) | custom expression `Sum(case(is_completed,1,0)) / Sum(case(is_started,1,0))` saved as a Metric | measure with the same SQL, description from dbt |
| `withdrawal_rate` | `enrolments.withdrawal_rate` | saved Metric | measure |
| `avg_days_to_complete` | `enrolments.avg_days_to_complete` | Average of `days_to_complete` | measure |
| `at_risk_learners` | `enrolments.at_risk_learners` | Sum of `is_at_risk_day28` | measure |
| `seat_utilisation` | `account_weekly.seat_utilisation` | `Sum(active_learners) / Sum(seats)` on `fct_account_weekly` | measure |
| `content_engagement` | `learner_activity.content_engagement` | `Sum(clicks) / Distinct(learner_day_key)` | measure |
| `accounts_at_risk` | `account_weekly.accounts_at_risk` | Sum of `is_at_risk` | measure |

Notes
- **Looker**: syntax validated with the `lkml` parser (`tests/test_lookml.py`), **not executed in Looker** (no account).
  With the dbt Semantic Layer integration, the LookML measures can be replaced by the metrics themselves.
- **Metabase**: model the marts as Metabase "Models", then define "Metrics" with the formulas above; the descriptions
  come from dbt docs (Metabase can sync them). Not run locally here (the machine has Java 8; Metabase needs Java 21).
- **Omni**: reads dbt descriptions and can import dbt metrics; same mapping.
- Whatever the tool, the rule is the same: a tile shows a governed metric or is labelled as exploratory.
