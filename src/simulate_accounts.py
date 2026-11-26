"""Simulated B2B layer on top of OULAD (seed 42). Everything written here is SIMULATED and labelled as such.
Run from the repository root:  python src/simulate_accounts.py

Outputs (data/sim/):
  accounts.csv              60 fictional customer accounts ACC01..ACC60 (generic sector, plan, dates, hypothetical ARR)
  account_seats.csv         seats purchased per account and contract year
  learner_account_map.csv   each hashed learner_key -> one account
  vle_replay_batch.csv      a pipeline replay that re-sends one week of click rows for one account (event E2)
  requests.csv              10 requests from business teams (roles only)
  ai_raw_answers.csv        written by src/raw_table_answers.py (25 hand-written "raw-table" answers, event E7)
and data/_hidden_truth.csv (local only, removed before publishing): what was planted, to be found by the tests.

Modelling assumptions (docs/assumptions.md): OULAD module = programme, presentation = cohort; a learner belongs to one account.
"""
from __future__ import annotations

import sys

import duckdb
import numpy as np
import pandas as pd

from common import DATA, RAW, SIM

sys.stdout.reconfigure(encoding="utf-8")
rng = np.random.default_rng(42)
O = (RAW / "oulad").as_posix()
SECTORS = ["retail", "healthcare", "software", "manufacturing", "financial services", "logistics", "hospitality", "energy",
           "public sector", "education services"]
PLANS = ["Core", "Pro", "Enterprise"]
N_PLAN = {"Core": 30, "Pro": 18, "Enterprise": 12}
# share of new learners going to each plan, by first cohort year: the mix moves to Enterprise in 2014 (event E4)
MIX = {2013: {"Core": .50, "Pro": .35, "Enterprise": .15}, 2014: {"Core": .20, "Pro": .25, "Enterprise": .55}}
# target seat utilisation per plan and contract year: every plan goes DOWN in 2014 (event E4)
UTIL = {(2013, "Core"): .45, (2014, "Core"): .40, (2013, "Pro"): .60, (2014, "Pro"): .55,
        (2013, "Enterprise"): .85, (2014, "Enterprise"): .80}
PRICE = {"Core": 60, "Pro": 95, "Enterprise": 140}  # hypothetical EUR per seat per year
F1_ACCOUNT, F1_COHORT, F1_LEARNERS = "ACC17", ("BBB", "2014B"), 120
E2_ACCOUNT, E2_WEEK = "ACC23", "2014-03-10"

con = duckdb.connect()
con.execute(f"""
create macro learner_key(x) as substr(md5('oulad:' || x), 1, 16);
create macro cal_date(pres, d) as (cast(substr(pres, 1, 4) || case right(pres, 1) when 'B' then '-02-01' else '-10-01' end as date)
                                   + cast(d as integer));
create view info as select code_module, code_presentation, id_student
  from read_csv('{O}/studentInfo.csv', all_varchar=true);
create view reg as select code_module, code_presentation, id_student, try_cast(date_unregistration as integer) as unreg
  from read_csv('{O}/studentRegistration.csv', all_varchar=true);
create view vle as select * from read_csv('{O}/studentVle.csv', all_varchar=true);
""")

# ---------------------------------------------------------------- accounts
acc = []
i = 0
for plan in PLANS:
    for _ in range(N_PLAN[plan]):
        i += 1
        acc.append({"account_id": f"ACC{i:02d}", "plan": plan})
acc = pd.DataFrame(acc)
# shuffle ids across plans so that the number does not reveal the plan
acc["account_id"] = rng.permutation(acc["account_id"].to_numpy())
acc = acc.sort_values("account_id").reset_index(drop=True)
k = acc.index[acc.account_id == F1_ACCOUNT][0]
if acc.loc[k, "plan"] != "Core":  # ACC17 is a Core account; swap plans to keep 30/18/12
    j = acc.index[acc.plan == "Core"][0]
    acc.loc[j, "plan"], acc.loc[k, "plan"] = acc.loc[k, "plan"], "Core"
acc["sector"] = rng.choice(SECTORS, len(acc))
acc["size_weight"] = rng.lognormal(0, .6, len(acc))
acc["contract_start"] = pd.to_datetime("2013-01-01") + pd.to_timedelta(rng.integers(0, 30, len(acc)), "D")
acc.loc[acc.account_id == F1_ACCOUNT, "contract_start"] = pd.Timestamp("2014-01-15")
acc["renewal_date"] = pd.to_datetime("2014-11-03") + pd.to_timedelta(rng.integers(0, 220, len(acc)), "D")  

# ---------------------------------------------------------------- learners -> accounts
lr = con.sql("""
  select learner_key(id_student) as learner_key, id_student,
         min(cast(substr(code_presentation,1,4) as int)) as first_year,
         count(*) as n_enrol,
         bool_and(code_module = 'BBB' and code_presentation = '2014B') as only_bbb_2014b
  from info group by all order by learner_key""").df()
f1_pool = lr[lr.only_bbb_2014b].sort_values("learner_key")
f1_ids = set(f1_pool.sample(F1_LEARNERS, random_state=42).learner_key)
pool = acc[acc.account_id != F1_ACCOUNT]
assign = {}
for year, grp in lr[~lr.learner_key.isin(f1_ids)].groupby("first_year"):
    plans = rng.choice(PLANS, len(grp), p=[MIX[year][p] for p in PLANS])
    for plan in PLANS:
        keys = grp.learner_key.to_numpy()[plans == plan]
        cand = pool[pool.plan == plan]
        w = cand.size_weight / cand.size_weight.sum()
        for k, a in zip(keys, rng.choice(cand.account_id.to_numpy(), len(keys), p=w.to_numpy())):
            assign[k] = a
for k in f1_ids:
    assign[k] = F1_ACCOUNT
lmap = pd.DataFrame({"learner_key": list(assign), "account_id": list(assign.values())}).sort_values("learner_key")
con.register("lmap", lmap)

# ---------------------------------------------------------------- seats fitted to measured weekly activity (E4)
weekly = con.sql("""
  with act as (
    select distinct learner_key(v.id_student) as learner_key, date_trunc('week', cal_date(v.code_presentation, v.date)) as week_start
    from vle v join reg r using (code_module, code_presentation, id_student)
    where r.unreg is null or cast(v.date as int) <= r.unreg)
  select m.account_id, year(week_start) as contract_year, count(*) as learner_weeks
  from act join lmap m using (learner_key) where year(week_start) in (2013, 2014) group by all""").df()
n_weeks = {y: con.sql(f"select count(distinct date_trunc('week', d)) from range(date '{y-1}-12-25', date '{y+1}-01-07', interval 1 day) t(d) "
                       f"where year(date_trunc('week', d)) = {y}").fetchone()[0] for y in (2013, 2014)}
seats = []
for _, a in acc.iterrows():
    for y in (2013, 2014):
        if a.account_id == F1_ACCOUNT and y == 2013:
            continue
        lw = weekly[(weekly.account_id == a.account_id) & (weekly.contract_year == y)].learner_weeks.sum()
        avg = lw / n_weeks[y]
        s = max(10, int(np.ceil(avg / UTIL[(y, a.plan)] * rng.uniform(.92, 1.08))))
        seats.append({"account_id": a.account_id, "contract_year": y, "seats_purchased": s})
    seats.append({"account_id": a.account_id, "contract_year": 2015, "seats_purchased": seats[-1]["seats_purchased"]})
seats = pd.DataFrame(seats)
s14 = seats[seats.contract_year == 2014].set_index("account_id").seats_purchased
acc["arr_eur_hypothetical"] = [int(s14[a] * PRICE[p]) for a, p in zip(acc.account_id, acc.plan)]

# ---------------------------------------------------------------- E2: replay of one week of clicks for one account
replay = con.sql(f"""
  select v.code_module, v.code_presentation, v.id_student, v.id_site, v.date, v.sum_click
  from vle v join lmap m on m.learner_key = learner_key(v.id_student)
  where m.account_id = '{E2_ACCOUNT}' and date_trunc('week', cal_date(v.code_presentation, v.date)) = date '{E2_WEEK}'
  order by all""").df()
replay["load_id"] = "replay_2014-03-17"

# ---------------------------------------------------------------- requests (roles only)
req = pd.DataFrame([
    ("R01", "Product manager", "How many learners are active each week, and is it growing?", 5, "answered", 3.0),
    ("R02", "CSM lead", "Seat utilisation per account in the 90 days before renewal", 10, "answered", 4.5),
    ("R03", "Operations manager", "Completion rate per programme, one number we can all quote", 5, "answered", 2.5),
    ("R04", "Sales lead", "Which accounts are at risk of not renewing?", 7, "answered", 4.0),
    ("R05", "Data engineer", "Why does the legacy engagement dashboard cost so much to load?", 10, "answered", 3.5),
    ("R06", "Product manager", "Which content types drive engagement (clicks per active learner)?", 5, "answered", 2.0),
    ("R07", "CSM lead", "Why do the CS and Product completion numbers differ?", 3, "answered", 2.0),
    ("R08", "Head of Customer Success", "Can my team ask these questions to an AI assistant safely?", 15, "answered", 6.0),
    ("R09", "Operations manager", "Which learners need a nudge in the first month?", 7, "answered", 3.0),
    ("R10", "Sales lead", "Alert: ACC17 active learners -100% week of 2014-10-20. Churn?", 1, "answered", 1.0),
], columns=["request_id", "requester_role", "question", "due_days", "status", "hours_spent"])

# ---------------------------------------------------------------- hidden truth (local only)
truth = pd.DataFrame([
    ("E1", "definitions", "completion rate", "three team definitions (Product, CS, Sales) differ by more than 10 points"),
    ("E2", E2_ACCOUNT, E2_WEEK, f"{len(replay)} click rows re-sent by a pipeline replay"),
    ("E3", "legacy_sales_enrolments", "all", "enrolments counted after joining clicks: fan-out"),
    ("E4", "plans", "2013 vs 2014", "seat utilisation up in total, down in every plan (mix shift to Enterprise)"),
    ("E5", "at-risk score", "day 28", "full-presentation features leak the outcome"),
    ("E6", "legacy engagement dashboard", "every load", "scans all 10.6M raw click rows"),
    ("E7", "raw-table answers", "25 questions", "fan-out and withdrawn-as-active errors"),
    ("E8", F1_ACCOUNT, "2014-10-20", f"only cohort {F1_COHORT[0]}-{F1_COHORT[1]} ended: planned end, not churn (F1)"),
], columns=["event", "entity", "when", "what"])

SIM.mkdir(parents=True, exist_ok=True)
acc.drop(columns="size_weight").assign(contract_start=lambda d: d.contract_start.dt.date, renewal_date=lambda d: d.renewal_date.dt.date) \
   .to_csv(SIM / "accounts.csv", index=False)
seats.to_csv(SIM / "account_seats.csv", index=False)
lmap.to_csv(SIM / "learner_account_map.csv", index=False)
replay.to_csv(SIM / "vle_replay_batch.csv", index=False)
req.to_csv(SIM / "requests.csv", index=False)
truth.to_csv(DATA / "_hidden_truth.csv", index=False)
print(f"accounts {len(acc)} ({acc.plan.value_counts().to_dict()}), learners mapped {len(lmap)}, ACC17 learners "
      f"{(lmap.account_id == F1_ACCOUNT).sum()}, replay rows {len(replay)}, seats rows {len(seats)}")
