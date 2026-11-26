"""Build site/dashboard/index.html (5 tabs, self-contained) with dash_kit.
Every chart card carries a PUBLIC DATA / SIMULATED / PUBLIC + SIMULATED tag. Numbers come from data/output.
Run from the repository root:  python src/build_dashboard.py
"""
from __future__ import annotations

import json

import pandas as pd

from common import OUT, TITLE, key_numbers
from dash_kit import build

K = key_numbers()
TAG = {"pub": '<span class="tag pub">PUBLIC DATA</span>', "sim": '<span class="tag sim">SIMULATED</span>',
       "mix": '<span class="tag mix">PUBLIC + SIMULATED</span>'}


def rec(name: str) -> list[dict]:
    return json.loads(pd.read_csv(OUT / f"{name}.csv").to_json(orient="records"))


def chart(pid: str, title: str, tag: str, note: str) -> str:
    return f'<div class="card"><h2>{title} {TAG[tag]}</h2><div id="{pid}" class="plot"></div><p>{note}</p></div>'


def text(title: str, html: str, tag: str = "") -> str:
    return f'<div class="card"><h2>{title} {TAG.get(tag, "")}</h2>{html}</div>'


def kpi(label: str, value: str, note: str, tag: str) -> str:
    return f'<div class="card"><h2>{label} {TAG[tag]}</h2><div class="big">{value}</div><p>{note}</p></div>'


def tbl(rows: list[dict], cols: list[tuple[str, str]]) -> str:
    head = "".join(f"<th>{h}</th>" for _, h in cols)
    body = "".join("<tr>" + "".join(f"<td>{r.get(c, '')}</td>" for c, _ in cols) + "</tr>" for r in rows)
    return f'<table class="t"><tr>{head}</tr>{body}</table>'


ev = rec("mcp_eval")
for r in ev:
    for k in ("reference_value", "raw_table_value", "mcp_value"):
        v = r[k]
        r[k] = f"{v:,.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else f"{v:,}"
    r["raw_ok"] = "yes" if r["raw_correct"] else "<b style='color:#D03B3B'>no</b>"
    r["mcp_ok"] = "yes" if r["mcp_correct"] else "no"
tests = rec("tests")
cost = rec("cost_benchmark")
defs = rec("completion_definitions")
alerts = rec("alerts")

kpis = ('<div class="kpis">'
        + kpi("dbt tests passing", K["dbt_tests"], "generic + singular, run by dbt build", "pub")
        + kpi("Completion rate", K["governed_completion"], f"one definition (legacy tiles: {K['legacy_completion_range']})", "pub")
        + kpi("Fewer rows read", K["rows_read_cut"], "weekly-actives tile, legacy vs weekly table", "pub")
        + kpi("Right answers via MCP", K["mcp_accuracy"], f"raw-table SQL: {K['raw_accuracy']}", "sim")
        + "</div>")
tabs = [
    ("Learning activity", kpis + '<div class="grid">'
     + chart("p_weekly", "Weekly active learners, governed vs legacy", "pub",
             "Governed = clicks before unregistration. Calendar dates by assumption (B = 1 Feb, J = 1 Oct). OULAD, CC BY 4.0.")
     + chart("p_ret", "Cohort retention: share of started enrolments active each week", "pub", "One line per presentation (cohort).")
     + chart("p_funnel", "Funnel: enrolled to completed", "pub", "All 22 cohorts, 32,593 enrolments.")
     + text("Public learning-platform data used as a stand-in. No 360Learning data.",
            "<p>OULAD is a UK university dataset (2013-2014), not a corporate LMS. Module = programme, presentation = cohort, "
            "learner &rarr; account are modelling assumptions. Accounts, seats, requests, legacy queries and the 8 events are SIMULATED.</p>")
     + "</div>"),
    ("Completion & risk", '<div class="grid">'
     + chart("p_defs", "E1: three legacy 'completion rates' and the governed one", "pub",
             "Governed: (Pass + Distinction) / started enrolments. The Sales and CS formulas are renamed, not deleted.")
     + chart("p_prog", "Completion and withdrawal rate by programme", "pub", "Governed definitions, started enrolments.")
     + chart("p_auc", "E5: AUC of a low-clicks risk score", "pub",
             f"Whole presentation (leaky) {K['auc_leaky']} vs up to day 28 (usable) {K['auc_day28']}.")
     + chart("p_q", "Completion by day-28 clicks quartile", "pub", "Within each cohort; started and still enrolled on day 28.")
     + "</div>"),
    ("Accounts", '<div class="grid">'
     + chart("p_simpson", "E4: seat utilisation by plan, 2013 vs 2014", "sim",
             f"Total {K['util_total']}, but every plan falls: the seat mix moved to Enterprise.")
     + chart("p_acc17", "F1: ACC17 weekly active learners", "mix",
             "Its only cohort BBB-2014B ended on 23 Sep 2014. Legacy alert in red; the governed alert stays silent.")
     + chart("p_renew", "Seat utilisation in the 13 weeks before renewal", "sim", "One bar per account (R02).")
     + text("Account alerts: legacy vs governed", tbl(alerts, [("account_id", "Account"), ("week_start", "Week"),
            ("active_prev_4w", "Prev. 4 w"), ("active_last_4w", "Last 4 w"), ("running_cohorts", "Running cohorts"),
            ("naive_drop_flag", "Legacy alert"), ("is_at_risk", "Governed alert")]), "sim")
     + "</div>"),
    ("Trust & cost", '<div class="grid">'
     + chart("p_cost", "E6: rows read per load of the weekly-actives tile (log scale)", "pub",
             "Median time of 3 runs, local DuckDB. No Snowflake credit figure is claimed.")
     + chart("p_fan", "E3: enrolments, right grain vs legacy fan-out", "pub", "Legacy Sales tile counted enrolments after joining submissions.")
     + text("E2: replayed load removed", "<p>A pipeline replay re-sent 2,375 click rows for ACC23, week of 10 March 2014 (SIMULATED). "
            "Staging keeps the earliest load per (learner, cohort, content, day): staged rows equal the initial 10,655,280.</p>", "sim")
     + text(f"All checks ({len(tests)})", '<div style="max-height:300px;overflow:auto">'
            + tbl(tests, [("test", "Test"), ("passed", "Passed"), ("detail", "Detail")]) + "</div>", "pub")
     + "</div>"),
    ("AI self-service & market", '<div class="grid">'
     + chart("p_eval", "E7: right answers by team, raw-table SQL vs MCP server", "sim",
             "Raw-table answers written by hand (no language model). Reference = MetricFlow.")
     + chart("p_cpf", "Market context: CPF training files by delivery mode", "pub",
             "Mon Compte Formation (Caisse des Dépôts, Licence Ouverte 2.0). Context only, no causal link.")
     + text("The 25 evaluation questions", '<div style="max-height:320px;overflow:auto">'
            + tbl(ev, [("question_id", "#"), ("question", "Question"), ("reference_value", "Reference"),
                       ("raw_table_value", "Raw-table"), ("raw_ok", "Raw ok"), ("mcp_value", "MCP"), ("mcp_ok", "MCP ok")]) + "</div>", "sim")
     + chart("p_euro", "Adults (25-64) in education or training, 2022", "pub", "Eurostat AES, trng_aes_100. FE = formal, NFE = non-formal.")
     + "</div>"),
]
data = {"weekly": rec("weekly_active"), "ret": rec("cohort_retention"), "funnel": rec("funnel"), "defs": defs,
        "prog": rec("completion_by_program"), "auc": rec("at_risk_eval"), "q": rec("day28_quartiles"),
        "simpson": rec("seat_utilisation_plan_year"), "acc17": rec("acc17_weekly"), "renew": rec("renewal_utilisation"),
        "cost": cost, "fan": rec("fanout"), "eval": rec("mcp_eval_by_team"), "cpf": rec("market_cpf"), "euro": rec("eurostat")}
js = r"""
P('p_weekly', [{x:D.weekly.map(r=>r.week_start), y:D.weekly.map(r=>r.legacy_active_learners), name:'legacy tile', line:{color:C.grey, width:3}},
               {x:D.weekly.map(r=>r.week_start), y:D.weekly.map(r=>r.active_learners), name:'governed', line:{color:C.a}}], {});
const pres = [...new Set(D.ret.map(r=>r.presentation_code))];
P('p_ret', pres.map(p => ({x:D.ret.filter(r=>r.presentation_code===p).map(r=>r.week_since_start), y:D.ret.filter(r=>r.presentation_code===p).map(r=>r.retention),
  name:p, line:{color: p==='2014J' ? C.a : C.grey, width: p==='2014J' ? 3 : 1.2}})), {yaxis:{tickformat:'.0%'}, xaxis:{title:'weeks since start'}});
P('p_funnel', [{type:'bar', orientation:'h', y:D.funnel.map(r=>r.step).reverse(), x:D.funnel.map(r=>r.enrolments).reverse(), marker:{color:C.a},
  text:D.funnel.map(r=>fmt(r.enrolments)).reverse(), textposition:'auto'}], {margin:{l:230,r:15,t:10,b:30}});
P('p_defs', [{type:'bar', x:D.defs.map(r=>r.definition), y:D.defs.map(r=>r.value), marker:{color:D.defs.map(r=>r.ord===4?C.a:C.grey)},
  text:D.defs.map(r=>(r.value*100).toFixed(1)+'%'), textposition:'outside'}], {yaxis:{tickformat:'.0%', range:[0,0.8]}});
P('p_prog', [{type:'bar', x:D.prog.map(r=>r.program_code), y:D.prog.map(r=>r.completion_rate), name:'completion', marker:{color:C.a}},
             {type:'bar', x:D.prog.map(r=>r.program_code), y:D.prog.map(r=>r.withdrawal_rate), name:'withdrawal', marker:{color:C.grey}}], {yaxis:{tickformat:'.0%'}});
P('p_auc', [{type:'bar', x:D.auc.map(r=>r.variant==='day28_only'?'Up to day 28 (usable)':'Whole presentation (leaky)'), y:D.auc.map(r=>r.auc),
  marker:{color:D.auc.map(r=>r.variant==='day28_only'?C.a:C.grey)}, text:D.auc.map(r=>r.auc.toFixed(2)), textposition:'outside'}], {yaxis:{range:[0,1]}});
P('p_q', [{type:'bar', x:D.q.map(r=>'Q'+r.quartile), y:D.q.map(r=>r.completion_rate), marker:{color:D.q.map(r=>r.quartile===1?C.bad:C.a)},
  text:D.q.map(r=>(r.completion_rate*100).toFixed(0)+'%'), textposition:'outside'}], {yaxis:{tickformat:'.0%', range:[0,1]}, xaxis:{title:'day-28 clicks quartile (Q1 = lowest)'}});
const plans = [...new Set(D.simpson.map(r=>r.plan))];
P('p_simpson', plans.map(p => ({x:D.simpson.filter(r=>r.plan===p).map(r=>String(r.contract_year)), y:D.simpson.filter(r=>r.plan===p).map(r=>r.seat_utilisation),
  name:p, mode:'lines+markers', line:{color: p==='All plans' ? C.a : C.grey, width: p==='All plans' ? 4 : 1.5}})), {yaxis:{tickformat:'.0%'}});
P('p_acc17', [{x:D.acc17.map(r=>r.week_start), y:D.acc17.map(r=>r.active_learners), name:'active learners', line:{color:C.a}},
              {x:D.acc17.filter(r=>r.naive_drop_flag).map(r=>r.week_start), y:D.acc17.filter(r=>r.naive_drop_flag).map(r=>r.active_learners),
               mode:'markers', name:'legacy alert', marker:{color:C.bad, size:9}}], {});
P('p_renew', [{type:'bar', x:D.renew.map(r=>r.account_id), y:D.renew.map(r=>r.utilisation_13w_before_renewal),
  marker:{color:D.renew.map(r=>r.plan==='Enterprise'?C.a:(r.plan==='Pro'?'#7FB0EC':C.grey))}}], {yaxis:{tickformat:'.0%'}, xaxis:{tickangle:-60, tickfont:{size:9}}});
P('p_cost', [{type:'bar', x:['Legacy tile (raw file)','Activity fact (incremental)','Weekly account table'], y:D.cost.map(r=>r.rows_scanned),
  marker:{color:[C.grey,'#9CC3F2',C.a]}, text:D.cost.map(r=>fmt(r.rows_scanned)+' rows, '+r.median_seconds+' s'), textposition:'outside'}], {yaxis:{type:'log'}});
P('p_fan', [{type:'bar', x:['fct_enrolments','Legacy Sales tile'], y:[D.fan[0].governed_enrolments, D.fan[0].legacy_enrolments], marker:{color:[C.a, C.grey]},
  text:[fmt(D.fan[0].governed_enrolments), fmt(D.fan[0].legacy_enrolments)], textposition:'outside'}], {});
const ev = D.eval.filter(r=>r.team!=='All teams');
P('p_eval', [{type:'bar', y:ev.map(r=>r.team), x:ev.map(r=>r.raw_table_accuracy), orientation:'h', name:'raw-table SQL', marker:{color:C.grey}},
             {type:'bar', y:ev.map(r=>r.team), x:ev.map(r=>r.mcp_accuracy), orientation:'h', name:'MCP server', marker:{color:C.a}}],
  {xaxis:{tickformat:'.0%', range:[0,1.05]}, margin:{l:130,r:15,t:10,b:40}});
const modes = ['Remote','Blended','In person'];
P('p_cpf', modes.map((m,i) => ({type:'bar', x:D.cpf.filter(r=>r.delivery_mode===m).map(r=>String(r.year)), y:D.cpf.filter(r=>r.delivery_mode===m).map(r=>r.share_of_year),
  name:m, marker:{color:[C.a,'#9CC3F2',C.grey][i]}})), {barmode:'stack', yaxis:{tickformat:'.0%'}});
const types = ['FE_NFE','NFE','FE'];
P('p_euro', ['FR','EU27_2020'].map((g,i) => ({type:'bar', x:types, y:types.map(t => (D.euro.find(r=>r.geo===g && r.training_type===t)||{}).participation_pct),
  name:g, marker:{color:[C.a,C.grey][i]}})), {yaxis:{ticksuffix:'%'}});
"""

build(TITLE, "Companion to the report. Real sources: OULAD (CC BY 4.0), Mon Compte Formation, Eurostat. Simulated: customer accounts, "
      "seats, requests, legacy queries, raw-table answers and events. Every chart is labelled.", tabs, data, js)
