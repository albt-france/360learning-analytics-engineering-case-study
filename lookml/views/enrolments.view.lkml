view: enrolments {
  sql_table_name: main.fct_enrolments ;;
  description: "One row per enrolment (learner x cohort)."

  dimension: enrolment_key { primary_key: yes hidden: yes type: string sql: ${TABLE}.enrolment_key ;; }
  dimension: account_id { type: string sql: ${TABLE}.account_id ;; }
  dimension: plan { type: string sql: ${TABLE}.plan ;; }
  dimension: program_code { label: "Programme" type: string sql: ${TABLE}.program_code ;; }
  dimension: cohort_code { label: "Cohort" type: string sql: ${TABLE}.cohort_code ;; }
  dimension: presentation_code { type: string sql: ${TABLE}.presentation_code ;; }
  dimension: final_result { type: string sql: ${TABLE}.final_result ;; }
  dimension: enrolment_status { type: string sql: ${TABLE}.enrolment_status ;; }
  dimension: is_started { type: yesno sql: ${TABLE}.is_started ;; }
  dimension: is_completed { type: yesno sql: ${TABLE}.is_completed ;; }
  dimension: is_at_risk_day28 { label: "At risk on day 28" type: yesno sql: ${TABLE}.is_at_risk_day28 ;; }
  dimension_group: cohort_start { type: time timeframes: [date, week, month, year] datatype: date sql: ${TABLE}.cohort_start_date ;; }

  measure: enrolments {
    type: count
    description: "How many enrolments (one learner in one cohort). Counted once per enrolment, never after a join."
  }
  measure: started_enrolments { hidden: yes type: sum sql: case when ${TABLE}.is_started then 1 else 0 end ;; }
  measure: completed_enrolments { hidden: yes type: sum sql: case when ${TABLE}.is_completed then 1 else 0 end ;; }
  measure: withdrawn_after_start { hidden: yes type: sum sql: case when ${TABLE}.is_withdrawn_after_start then 1 else 0 end ;; }
  measure: completion_rate {
    type: number
    value_format_name: percent_1
    description: "Share of started enrolments that finished with Pass or Distinction. Learners who withdrew before day 1 are excluded; withdrawals after the start count as not completed. The only metric called completion rate."
    sql: 1.0 * ${completed_enrolments} / nullif(${started_enrolments}, 0) ;;
  }
  measure: withdrawal_rate {
    type: number
    value_format_name: percent_1
    description: "Share of started enrolments that ended as Withdrawn."
    sql: 1.0 * ${withdrawn_after_start} / nullif(${started_enrolments}, 0) ;;
  }
  measure: avg_days_to_complete {
    type: average
    value_format_name: decimal_1
    description: "For learners who completed: average number of days from the cohort start to their last assessed submission."
    sql: ${TABLE}.days_to_complete ;;
  }
  measure: at_risk_learners {
    type: sum
    description: "Learners still enrolled on day 28 whose clicks up to day 28 are in the bottom quarter of their cohort. Uses only what is known on day 28."
    sql: case when ${TABLE}.is_at_risk_day28 then 1 else 0 end ;;
  }
}
