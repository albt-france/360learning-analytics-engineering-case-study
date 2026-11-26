view: accounts {
  sql_table_name: main.dim_account ;;
  description: "SIMULATED fictional customer accounts ACC01..ACC60."

  dimension: account_id { primary_key: yes type: string sql: ${TABLE}.account_id ;; }
  dimension: sector { type: string sql: ${TABLE}.sector ;; }
  dimension: plan { type: string sql: ${TABLE}.plan ;; }
  dimension: renewal_date { type: date sql: ${TABLE}.renewal_date ;; }
  dimension: seats_2014 { type: number sql: ${TABLE}.seats_2014 ;; }
  dimension: arr_eur_hypothetical { label: "ARR (hypothetical, EUR)" type: number sql: ${TABLE}.arr_eur_hypothetical ;; }
}
