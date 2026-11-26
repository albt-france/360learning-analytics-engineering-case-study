view: learner_activity {
  sql_table_name: main.fct_learner_activity_daily ;;
  description: "One row per learner x cohort x day x content type."

  dimension: activity_key { primary_key: yes hidden: yes type: string sql: ${TABLE}.activity_key ;; }
  dimension: account_id { type: string sql: ${TABLE}.account_id ;; }
  dimension: plan { type: string sql: ${TABLE}.plan ;; }
  dimension: program_code { label: "Programme" type: string sql: ${TABLE}.program_code ;; }
  dimension: cohort_code { label: "Cohort" type: string sql: ${TABLE}.cohort_code ;; }
  dimension: activity_type { label: "Content type" type: string sql: ${TABLE}.activity_type ;; }
  dimension: counts_as_active { type: yesno sql: ${TABLE}.counts_as_active ;; }
  dimension_group: activity { type: time timeframes: [date, week, month, year] datatype: date sql: ${TABLE}.activity_date ;; }

  measure: active_learners {
    type: count_distinct
    description: "How many different learners clicked at least once in the period. Clicks made after a learner unregistered do not count."
    sql: case when ${TABLE}.counts_as_active then ${TABLE}.learner_key end ;;
  }
  measure: click_count { hidden: yes type: sum sql: case when ${TABLE}.counts_as_active then ${TABLE}.clicks else 0 end ;; }
  measure: active_learner_days { hidden: yes type: count_distinct sql: case when ${TABLE}.counts_as_active then ${TABLE}.learner_day_key end ;; }
  measure: content_engagement {
    type: number
    value_format_name: decimal_2
    description: "Average clicks per active learner-day, by content type if grouped by activity_type."
    sql: 1.0 * ${click_count} / nullif(${active_learner_days}, 0) ;;
  }
}
