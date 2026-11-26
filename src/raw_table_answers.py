"""SIMULATED "raw-table" answers for the 25 evaluation questions (event E7) -> data/sim/ai_raw_answers.csv.

No language model is called. Each query below was written by hand to show what an assistant connected to the RAW
tables could plausibly write: some are right, others carry the classic traps (fan-out join, withdrawn learners
counted as active, one of the old completion definitions, leaky or global thresholds, alert without context).
They run on raw views created by tests/eval_mcp.py (raw_* = OULAD files incl. the replayed rows, sim_* = accounts).
Run from the repository root:  python src/raw_table_answers.py
"""
from __future__ import annotations

import pandas as pd

from common import SIM

ACC = "substr(md5('oulad:' || i.id_student), 1, 16)"  # how the raw assistant joins learners to accounts
STARTED = "(try_cast(r.date_unregistration as int) is null or try_cast(r.date_unregistration as int) > 0)"
ENR = "raw_student_info i join raw_registration r using (code_module, code_presentation, id_student)"

A = {
    "Q01": ("cohort year used instead of calendar dates; withdrawn learners counted",
            "select count(distinct id_student) from raw_clicks where code_presentation like '2014%'"),
    "Q02": ("withdrawn learners counted as active",
            "select count(distinct id_student) from raw_clicks where cal_date(code_presentation, date) between '2014-03-10' and '2014-03-16'"),
    "Q03": ("old Product definition (all enrolments in the denominator)",
            "select avg(case when final_result in ('Pass','Distinction') then 1.0 else 0 end) from raw_student_info"),
    "Q04": ("old CS definition (Distinction not counted)",
            "select count(*) filter (where final_result = 'Pass') * 1.0 / count(*) filter (where final_result <> 'Withdrawn') "
            "from raw_student_info where code_module = 'BBB'"),
    "Q05": ("none",
            f"select count(*) filter (where i.final_result in ('Pass','Distinction')) * 1.0 / count(*) from {ENR} "
            f"where i.code_presentation = '2014J' and {STARTED}"),
    "Q06": ("withdrawals before the start counted",
            "select avg(case when final_result = 'Withdrawn' then 1.0 else 0 end) from raw_student_info"),
    "Q07": ("none",
            f"select count(*) filter (where i.final_result = 'Withdrawn') * 1.0 / count(*) from {ENR} "
            f"where i.code_module = 'CCC' and {STARTED}"),
    "Q08": ("none", "select count(*) from raw_student_info"),
    "Q09": ("fan-out: enrolments counted after joining click rows",
            "select count(*) from raw_student_info i join raw_clicks c using (code_module, code_presentation, id_student) "
            "where i.code_presentation = '2013B'"),
    "Q10": ("average over all submissions instead of the last one per completer",
            "select avg(try_cast(s.date_submitted as int)) from raw_submissions s join raw_assessments a using (id_assessment) "
            "join raw_student_info i on i.id_student = s.id_student and i.code_module = a.code_module "
            "and i.code_presentation = a.code_presentation where i.final_result in ('Pass','Distinction')"),
    "Q11": ("yearly distinct learners divided by seats (not weekly)",
            "select (select count(distinct id_student) from raw_clicks where year(cal_date(code_presentation, date)) = 2014) * 1.0 "
            "/ (select sum(seats_purchased) from sim_seats where contract_year = 2014)"),
    "Q12": ("yearly distinct learners divided by seats (not weekly)",
            f"select (select count(distinct i.id_student) from raw_clicks i join sim_map m on m.learner_key = {ACC} "
            "join sim_accounts a using (account_id) where a.plan = 'Enterprise' and year(cal_date(i.code_presentation, i.date)) = 2014) * 1.0 "
            "/ (select sum(s.seats_purchased) from sim_seats s join sim_accounts a using (account_id) where a.plan = 'Enterprise' and s.contract_year = 2014)"),
    "Q13": ("weeks without activity dropped from the average; withdrawn learners counted",
            f"with w as (select date_trunc('week', cal_date(i.code_presentation, i.date)) as wk, count(distinct i.id_student) as n "
            f"from raw_clicks i join sim_map m on m.learner_key = {ACC} where m.account_id = 'ACC05' "
            "and year(date_trunc('week', cal_date(i.code_presentation, i.date))) = 2014 group by 1) "
            "select avg(n) / (select seats_purchased from sim_seats where account_id = 'ACC05' and contract_year = 2014) from w"),
    "Q14": ("none",
            f"select count(distinct i.id_student) from raw_clicks i join sim_map m on m.learner_key = {ACC} "
            "where m.account_id = 'ACC17' and cal_date(i.code_presentation, i.date) between '2014-10-01' and '2014-10-31'"),
    "Q15": ("clicks per raw row instead of per learner-day",
            "select sum(try_cast(c.sum_click as int)) * 1.0 / count(*) from raw_clicks c join raw_content v using (id_site) "
            "where v.activity_type = 'quiz'"),
    "Q16": ("replayed rows and withdrawn learners included",
            "select sum(try_cast(c.sum_click as int)) * 1.0 / count(distinct c.id_student || c.code_module || c.date) "
            "from raw_clicks c join raw_content v using (id_site) where v.activity_type = 'forumng'"),
    "Q17": ("one global threshold instead of one per cohort; withdrawn learners kept",
            "with c as (select i.id_student, i.code_module, i.code_presentation, coalesce(sum(try_cast(k.sum_click as int)) "
            "filter (where try_cast(k.date as int) <= 28), 0) as c28 from raw_student_info i left join raw_clicks k "
            "using (code_module, code_presentation, id_student) group by all) "
            "select count(*) from c where code_presentation = '2014J' and c28 < (select quantile_cont(c28, 0.25) from c)"),
    "Q18": ("leakage: clicks of the whole presentation used",
            "with c as (select i.code_module, i.code_presentation, i.id_student, coalesce(sum(try_cast(k.sum_click as int)), 0) as tot "
            "from raw_student_info i left join raw_clicks k using (code_module, code_presentation, id_student) group by all), "
            "r as (select *, percent_rank() over (partition by code_module, code_presentation order by tot) as pr from c) "
            "select count(*) from r where code_module = 'DDD' and pr < 0.25"),
    "Q19": ("legacy alert rule: drop without checking whether a cohort is still running",
            f"with w as (select m.account_id, date_trunc('week', cal_date(i.code_presentation, i.date)) as wk, count(distinct i.id_student) as n "
            f"from raw_clicks i join sim_map m on m.learner_key = {ACC} group by all), "
            "a as (select account_id, sum(n) filter (where wk between date '2014-09-29' and date '2014-10-20') as last4, "
            "sum(n) filter (where wk between date '2014-09-01' and date '2014-09-22') as prev4 from w group by 1) "
            "select count(*) from a where prev4 >= 10 and coalesce(last4, 0) <= 0.2 * prev4"),
    "Q20": ("none",
            f"select count(*) filter (where i.final_result in ('Pass','Distinction')) * 1.0 / count(*) from {ENR} "
            f"join sim_map m on m.learner_key = {ACC} join sim_accounts a using (account_id) where a.plan = 'Pro' and {STARTED}"),
    "Q21": ("none",
            f"select count(*) filter (where i.final_result = 'Withdrawn') * 1.0 / count(*) from {ENR} "
            f"join sim_map m on m.learner_key = {ACC} join sim_accounts a using (account_id) where a.plan = 'Enterprise' and {STARTED}"),
    "Q22": ("withdrawn learners counted as active",
            "select count(distinct id_student) from raw_clicks where code_module = 'FFF' and year(cal_date(code_presentation, date)) = 2013"),
    "Q23": ("none",
            f"select count(*) from raw_student_info i join sim_map m on m.learner_key = {ACC} where m.account_id = 'ACC10'"),
    "Q24": ("none",
            "with l as (select s.id_student, max(try_cast(s.date_submitted as int)) as last_day from raw_submissions s "
            "join raw_assessments a using (id_assessment) join raw_student_info i on i.id_student = s.id_student "
            "and i.code_module = a.code_module and i.code_presentation = a.code_presentation "
            "where a.code_module = 'AAA' and i.final_result in ('Pass','Distinction') group by s.id_student, a.code_presentation) "
            "select avg(last_day) from l"),
    "Q25": ("old Sales definition (withdrawals ignored)",
            "select count(*) filter (where final_result in ('Pass','Distinction')) * 1.0 / count(*) filter (where final_result <> 'Withdrawn') "
            "from raw_student_info where code_presentation like '2013%'"),
}

if __name__ == "__main__":
    df = pd.DataFrame([{"question_id": k, "planted_trap": v[0], "raw_sql": v[1]} for k, v in A.items()])
    df.to_csv(SIM / "ai_raw_answers.csv", index=False, encoding="utf-8")
    print(f"{len(df)} raw-table answers written ({(df.planted_trap != 'none').sum()} with a planted trap)")
