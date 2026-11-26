view: account_weekly {
  sql_table_name: main.fct_account_weekly ;;
  description: "One row per account x week (SIMULATED accounts and seats, PUBLIC activity)."

  dimension: account_week_key { primary_key: yes hidden: yes type: string sql: ${TABLE}.account_week_key ;; }
  dimension: account_id { type: string sql: ${TABLE}.account_id ;; }
  dimension: plan { type: string sql: ${TABLE}.plan ;; }
  dimension: contract_year { type: number sql: ${TABLE}.contract_year ;; }
  dimension: is_at_risk { label: "At risk (governed)" type: yesno sql: ${TABLE}.is_at_risk ;; }
  dimension: naive_drop_flag { label: "Legacy drop alert" type: yesno sql: ${TABLE}.naive_drop_flag ;; }
  dimension_group: week { type: time timeframes: [week, month, quarter, year] datatype: date sql: ${TABLE}.week_start ;; }

  measure: active_learner_weeks { hidden: yes type: sum sql: ${TABLE}.active_learners ;; }
  measure: seat_weeks { hidden: yes type: sum sql: ${TABLE}.seats ;; }
  measure: seat_utilisation {
    type: number
    value_format_name: percent_1
    description: "Weekly active learners divided by seats purchased, averaged over the weeks of the period (SIMULATED seats)."
    sql: 1.0 * ${active_learner_weeks} / nullif(${seat_weeks}, 0) ;;
  }
  measure: accounts_at_risk {
    type: sum
    description: "Account-weeks where active learners of the last 4 weeks fell to 20% or less of the 4 weeks before, WHILE a cohort of the account is still running. A drop after the planned end of a programme is not counted."
    sql: case when ${TABLE}.is_at_risk then 1 else 0 end ;;
  }
}
