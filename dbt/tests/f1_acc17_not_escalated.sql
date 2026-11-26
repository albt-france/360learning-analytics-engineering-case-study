-- F1: the governed alert (metric accounts_at_risk) never flags ACC17: its drop is the planned end of its only cohort.
select account_id, week_start
from {{ ref('fct_account_weekly') }}
where account_id = 'ACC17' and is_at_risk
