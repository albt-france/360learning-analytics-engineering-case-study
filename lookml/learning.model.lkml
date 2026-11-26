# Looker model for the learning marts. Syntax validated with the `lkml` parser (tests/test_lookml.py);
# NOT executed in Looker (no account used in this study). Measures repeat the semantic-layer definitions
# (dbt/models/semantic/metrics.yml) word for word; the dbt Semantic Layer integration can replace them later.
connection: "learning_warehouse"

include: "/lookml/views/*.view.lkml"

explore: enrolments {
  label: "Enrolments and completion"
  description: "Source of truth for completion, withdrawal and day-28 risk (one row per enrolment)."
  join: accounts {
    type: left_outer
    relationship: many_to_one
    sql_on: ${enrolments.account_id} = ${accounts.account_id} ;;
  }
}

explore: learner_activity {
  label: "Learner activity"
  description: "Daily activity by content type. Active = clicked before unregistering."
  join: accounts {
    type: left_outer
    relationship: many_to_one
    sql_on: ${learner_activity.account_id} = ${accounts.account_id} ;;
  }
}

explore: account_weekly {
  label: "Accounts: seats and alerts"
  description: "Seat utilisation and the governed account alert (SIMULATED accounts)."
  join: accounts {
    type: left_outer
    relationship: many_to_one
    sql_on: ${account_weekly.account_id} = ${accounts.account_id} ;;
  }
}
