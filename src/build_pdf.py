"""Build site/report/analytics_engineering_case_study.pdf: 7 pages (0 to 6), reference look (1600 x 900),
via pdf_kit (Edge headless). The build fails if a card overflows or if the page count is not 7.
Numbers come from data/output (key numbers via key_numbers(), copied word for word in the README).
Run from the repository root:  python src/build_pdf.py
"""
from __future__ import annotations

import pandas as pd
import yaml

import charts
from common import AI, COMPANY, OUT, ROOT, SIM, TITLE, key_numbers
from pdf_kit import card, img, page, render, table, tile

K = key_numbers()
CH = charts.build_all()
PUB, SIMT = "PUBLIC DATA", "SIMULATED"
READ_ON = "26/11/2026"


def rd(name: str) -> pd.DataFrame:
    return pd.read_csv(OUT / f"{name}.csv")


tests = rd("tests")
defs = rd("completion_definitions").set_index("ord")
ev = rd("mcp_eval")
auc = rd("at_risk_eval").set_index("variant")
cost = rd("cost_benchmark")
fan = rd("fanout").iloc[0]
funnel = rd("funnel").set_index("step_order").enrolments
cpf = rd("market_cpf")
cpf25 = cpf[cpf.year == 2025].set_index("delivery_mode")
euro = rd("eurostat")
eu = euro[euro.training_type == "FE_NFE"].set_index("geo").participation_pct
req = rd("requests")
ren = rd("renewal_utilisation")
replay_rows = len(pd.read_csv(SIM / "vle_replay_batch.csv"))
metrics = [m for m in yaml.safe_load((ROOT / "dbt/models/semantic/metrics.yml").read_text(encoding="utf-8"))["metrics"]
           if not (m.get("meta") or {}).get("helper")]
n_dbt = len(tests[~tests.test.str.startswith("X")])
ratio_rows = cost.rows_scanned.iloc[0] / cost.rows_scanned.iloc[2]
traps = ev[~ev.raw_correct].raw_planted_trap.str.split(";").str[0]

LINEAGE = """<svg viewBox="0 0 470 250" style="width:100%;height:calc(100% - 30px)" font-family="Segoe UI" font-size="11">
<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="#A3A19A"/></marker></defs>
<g fill="#FFFFFF" stroke="#E1E0D9">
<rect x="2" y="20" width="92" height="210" rx="6" fill="#F4F4F2"/><rect x="118" y="20" width="92" height="210" rx="6" fill="#F4F4F2"/>
<rect x="234" y="20" width="92" height="210" rx="6" fill="#F4F4F2"/><rect x="350" y="20" width="116" height="100" rx="6" fill="#E3EEFB" stroke="#2A78D6"/>
<rect x="350" y="132" width="116" height="44" rx="6"/><rect x="350" y="186" width="116" height="44" rx="6"/></g>
<g fill="#52514E" font-weight="700" font-size="10.5"><text x="10" y="14">SOURCES</text><text x="126" y="14">STAGING</text><text x="242" y="14">MARTS</text><text x="358" y="14">ONE DEFINITION</text></g>
<g fill="#2B2A27"><text x="10" y="44">OULAD files</text><text x="10" y="62">(7 CSV)</text><text x="10" y="92">CPF, Eurostat</text><text x="10" y="122">UK holidays</text>
<text x="10" y="152">sim accounts,</text><text x="10" y="168">seats, map</text><text x="10" y="198">replay batch</text>
<text x="126" y="44">14 stg_ views</text><text x="126" y="62">casts, '?'→null</text><text x="126" y="80">hashed keys</text><text x="126" y="98">column whitelist</text><text x="126" y="116">replay dedup</text>
<text x="126" y="150">2 int_ views</text><text x="126" y="168">grain fixed</text><text x="126" y="186">before keys</text>
<text x="242" y="44">5 dims</text><text x="242" y="62">fct_enrolments</text><text x="242" y="80">fct_activity</text><text x="242" y="96">(incremental)</text><text x="242" y="114">fct_assessments</text><text x="242" y="132">fct_account_</text><text x="242" y="148">weekly</text><text x="242" y="166">market context</text><text x="242" y="196">legacy views</text><text x="242" y="212">(comparison)</text>
<text x="358" y="40" font-weight="700" fill="#1C5CAB">Semantic layer</text><text x="358" y="58">MetricFlow YAML</text><text x="358" y="76">11 metrics</text><text x="358" y="94">definitions,</text><text x="358" y="110">owners</text>
<text x="358" y="152" font-weight="700">LookML</text><text x="358" y="168">3 explores</text><text x="358" y="206" font-weight="700">MCP server</text><text x="358" y="222">read-only, 4 tools</text></g>
<g stroke="#A3A19A" stroke-width="1.3" marker-end="url(#a)"><line x1="95" y1="125" x2="116" y2="125"/><line x1="211" y1="125" x2="232" y2="125"/>
<line x1="327" y1="70" x2="348" y2="70"/><line x1="408" y1="121" x2="408" y2="130"/><line x1="440" y1="121" x2="440" y2="184"/></g></svg>"""

pages = []
# ---------------------------------------------------------------- page 0: overview
qs = [("Why do three teams quote three completion rates, and which one is right?",
       f"They used three formulas ({K['legacy_completion_range']}); one governed rate: {K['governed_completion']}."),
      ("Can a model be trusted before people use it?", f"Yes, if grain, keys and joins are tested: {K['dbt_tests']} dbt tests pass."),
      ("Why is the engagement dashboard slow and costly?", f"It re-reads every raw click; modelled tables read {K['rows_read_cut']} fewer rows."),
      ("Can teams ask an assistant and get the right number?", f"Through governed metrics: {K['mcp_accuracy']}; on raw tables: {K['raw_accuracy']}."),
      ("ACC17 dropped to zero active learners: is it churn?", "No: its only cohort ended as planned. It is a renewal conversation.")]
recos = [f"<b>One metric, one definition, one owner</b>: <code>completion_rate</code> = {K['governed_completion']}; the two other formulas keep new names.",
         f"<b>Test the grain, not only the keys</b>: {K['dbt_tests']} dbt tests run on every build, including a replay de-duplication and a fan-out check.",
         f"<b>Serve dashboards from modelled tables</b>: the weekly tile reads {K['rows_read_cut']} fewer rows; the click fact is incremental.",
         f"<b>Give AI access through governed metrics only</b>: {K['mcp_accuracy']} right through the MCP server vs {K['raw_accuracy']} from raw tables.",
         "<b>Put context in alert definitions</b>: an account alert ignores cohorts that ended as planned; ACC17 goes to a renewal conversation, not a churn alarm."]
body0 = ('<div class="grid4">'
         + tile("DBT TESTS PASSING", K["dbt_tests"], "generic and singular tests, run by <code>dbt build</code> before anything else", PUB)
         + tile("ONE COMPLETION RATE", K["governed_completion"], f"one governed definition; the legacy tiles said {K['legacy_completion_range']}", PUB)
         + tile("FEWER ROWS READ", K["rows_read_cut"], f"weekly-actives tile: {cost.rows_scanned.iloc[0]:,} raw rows to {cost.rows_scanned.iloc[2]:,}", PUB)
         + tile("RIGHT ANSWERS VIA MCP", K["mcp_accuracy"], f"vs {K['raw_accuracy']} for hand-written raw-table SQL (SIMULATED answers)", SIMT)
         + '</div><div class="grid-1-1-1">'
         + card("<h2>Five questions, five answers</h2><ol class='qs'>" + "".join(f"<li>{q}<br><span style='color:#1C5CAB'>{a}</span></li>" for q, a in qs) + "</ol>")
         + card("<h2>Five recommendations</h2><ol class='reco'>" + "".join(f"<li>{r}</li>" for r in recos) + "</ol>")
         + card("<h2>What is real, what is simulated</h2>"
                "<p><b>Public learning-platform data used as a stand-in. No 360Learning data.</b></p>"
                "<p><b>Real</b>: OULAD (Open University, UK, 2013-2014; 32,593 enrolments, 10.66M click rows), French CPF training files, Eurostat adult-learning survey, UK holidays.</p>"
                "<p><b>Modelling assumption</b>: an OULAD module is a programme, a presentation is a cohort, each learner belongs to one customer account.</p>"
                "<p><b>Simulated</b> (seed 42): 60 accounts ACC01-ACC60 and their seats, 10 team requests, 3 legacy dashboard queries, 25 raw-table answers, 8 hidden events.</p>"
                "<p class='note'>Stack: SQL, dbt (DuckDB as the warehouse; the adapter switches to Snowflake), MetricFlow, LookML, an MCP server, Git.</p>")
         + "</div>")
pages.append(page(0, f"Trusted learning metrics for self-service: one definition per KPI, tested in dbt, served to BI and to an MCP server, gives {K['mcp_accuracy']} right answers",
                  "The first 6 months of an Analytics Engineer at an LMS vendor, rehearsed end to end on public learning data and a simulated customer layer.",
                  ["OVERVIEW"], body0, f"Sources: OULAD (CC BY 4.0), Caisse des Dépôts, Eurostat · read {READ_ON}", "p0"))

# ---------------------------------------------------------------- page 1: the role and the data
missions = [("M1", "Reliable, documented datasets and KPIs", "dbt project: 14 staging, 2 intermediate, 12 marts, every column described", "1 month"),
            ("M2", "Sources of truth, self-service BI", "semantic layer, LookML explores, docs/sources_of_truth.md", "1-3 months"),
            ("M3", "Data access through an MCP server, trustworthy AI analytics", "read-only MCP server on governed metrics, 25-question evaluation", "3 months"),
            ("M4", "Documentation, data models, good practice (with the analysts)", "metric dictionary, data issues log, contributing guide", "3-6 months"),
            ("M5", "Performance, reliability and cost (with data engineers)", "incremental fact, weekly aggregate, EXPLAIN ANALYZE", "6 months"),
            ("M6", "Partner of Product, Ops, CS, Sales; explain simply", "10 requests turned into testable requirements", "ongoing")]
body1 = ('<div class="grid-2-1"><div class="stack">'
         + card("<h2>What the job asks, and where this study answers it</h2>"
                + table(["", "Mission in the posting", "Delivered here", "When"], [list(m) for m in missions]), "auto")
         + img(CH["weekly_active"], PUB, f"Governed actives exclude clicks after unregistration; the legacy tile counts them. Calendar dates by assumption (B = 1 Feb, J = 1 Oct).")
         + '</div><div class="stack">'
         + card("<h2>The stand-in data, and its limits</h2><ul class='facts'>"
                "<li><b>OULAD</b>: 7 modules, 22 presentations, 32,593 enrolments of 28,785 learners, 6,364 content items, 10,655,280 daily click rows (39.6M clicks).</li>"
                "<li>Results: Pass 12,361, Withdrawn 10,156, Fail 7,052, Distinction 3,024.</li>"
                "<li>A UK university in 2013-2014, <b>not a corporate LMS</b>: module = programme, presentation = cohort, learner &rarr; account are <b>modelling assumptions</b>.</li>"
                "<li>Dates are days relative to the start (-25 to 269); demographic columns were not loaded; learner ids are re-hashed in staging.</li></ul>", "", PUB)
         + card("<h2>The company, in published facts</h2><ul class='facts'>"
                "<li>SIRENE: 360LEARNING, SIREN 512 663 733, active, Paris 3e, NAF 70.22Z, 250-499 employees.</li>"
                "<li>As stated in the posting: collaborative-learning LMS, 1,700 customer organisations, $240M raised, 400+ people in North America and EMEA.</li>"
                "<li>Hiring process: 5 steps, including a case study with the data team. No salary published.</li></ul>", "", PUB)
         + card("<h2>The simulated layer</h2><ul class='facts'>"
                "<li>60 accounts (30 Core, 18 Pro, 12 Enterprise), generic sectors, seats per year, renewal dates, hypothetical ARR.</li>"
                "<li>Each learner mapped to one account; 3 legacy team queries with competing definitions; 10 requests (roles only).</li>"
                "<li>8 hidden events E1-E8 planted, then found by tests named after them.</li></ul>", "", SIMT)
         + "</div></div>")
pages.append(page(1, "The posting asks for trusted KPIs, self-service and AI access; a public LMS-like dataset lets us rehearse all six missions",
                  f"Analytics Engineer posting (company ATS, created 21/10/2026, read {READ_ON}): Paris or full remote in France, SQL, dbt, Snowflake, Looker or Metabase, Git, MCP.",
                  [PUB, SIMT], body1, "OULAD, UCI id 349, CC BY 4.0 (Kuzilek et al., Scientific Data, 2017) · docs/assumptions.md"))

# ---------------------------------------------------------------- page 2: trusted datasets
issues = [("'?' and empty strings for missing dates and scores", "read as text, try_cast to NULL"),
          ("studentVle not unique on (learner, content, day)", "aggregate before setting a key"),
          ("Withdrawn without unregistration date (93) and Fail with one (9)", "status rule documented, kept"),
          ("3,097 enrolments unregistered on or before day 0", "excluded from 'started'"),
          ("Replay re-sent one week of rows for ACC23", "dedup by load in staging (E2)")]
body2 = ('<div class="grid3">'
         + card(f"<h2>Lineage: every model built with ref()</h2>{LINEAGE}", "", None)
         + img(CH["tests_summary"], PUB, "K = unique, not_null, relationships, accepted_values on every key; E1-E8, F1 = one singular test per event.")
         + card("<h2>How a model earns trust</h2><ul>"
                "<li><b>Grain first</b>: each fact states its grain; keys are set only after aggregation.</li>"
                "<li><b>Tests in the build</b>: <code>dbt build</code> stops on any failing test, so a broken model never reaches a dashboard.</li>"
                "<li><b>Docs next to code</b>: every model and column is described; definitions live in doc blocks; static docs are published.</li>"
                "<li><b>Materialisations chosen</b>: views for staging, tables for marts, incremental for the 5.4M-row activity fact.</li>"
                "<li><b>Privacy by whitelist</b>: staging selects listed columns only; ids are hashed.</li></ul>")
         + '</div><div class="grid3">'
         + img(CH["fanout"], PUB, "The legacy Sales tile counted enrolments after joining submissions.")
         + card(f"<h2>E2: a pipeline replay, found and removed</h2>"
                f"<p>A re-run re-sent <b>{replay_rows:,} click rows</b> for one account and one week. The test locates them in exactly one account-week (ACC23, week of 10 March 2014) and checks that staging keeps the initial load only: staged rows = {10655280:,}.</p>"
                "<p class='note'>Rule: when the same (learner, cohort, content, day) arrives from a later load, the later rows are dropped.</p>", "", SIMT)
         + card("<h2>Data issues log (extract)</h2>" + table(["Issue", "Handling"], issues), "", PUB)
         + "</div>")
pages.append(page(2, f"Trusted datasets: {K['dbt_tests']} dbt tests check grain, keys and relations, catch a replayed load and a fan-out join before anyone sees a number",
                  "Sources &rarr; staging &rarr; intermediate &rarr; marts, with tests and documentation in the same project (DuckDB as the warehouse, same SQL as Snowflake).",
                  [PUB, SIMT], body2, "dbt project in dbt/ · tests in dbt/tests/ · docs/data_issues_log.md · static docs in site/dbt-docs/"))

# ---------------------------------------------------------------- page 3: one definition per KPI
mrows = [[f"<code>{m['name']}</code>", m["description"].split(".")[0] + "."] for m in metrics
         if m["name"] in ("active_learners", "completion_rate", "withdrawal_rate", "seat_utilisation", "at_risk_learners", "accounts_at_risk")]
body3 = ('<div class="grid3">'
         + img(CH["definitions"], PUB, "Legacy formulas: completers / all enrolments; Pass / not withdrawn; (Pass + Distinction) / not withdrawn.")
         + img(CH["retention"], PUB, "Weekly activity of started enrolments by presentation (cohort), OULAD 2013-2014.")
         + card(f"<h2>E1: one completion rate, two renamed metrics</h2>"
                f"<p>The three tiles answered three different questions and called all of them 'completion rate' ({K['legacy_completion_range']}).</p>"
                f"<p><b>Governed</b>: (Pass + Distinction) / started enrolments = <b>{K['governed_completion']}</b>. Withdrawals before day 1 are not learners of the cohort; later withdrawals count as not completed.</p>"
                "<p>The Sales and CS formulas stay available as <code>pass_rate_among_assessed</code> and <code>pass_rate_excluding_distinction</code>: nothing is lost, nothing is ambiguous.</p>"
                "<p class='note'>A dbt test fails if the semantic layer exposes a second metric named completion_rate.</p>")
         + '</div><div class="grid3">'
         + img(CH["leakage"], PUB, f"AUC on {int(auc.loc['day28_only', 'population']):,} enrolments started and still enrolled on day 28.")
         + card("<h2>Semantic layer: definitions written once</h2>" + table(["Metric", "Definition (as shown to users)"], mrows), "", None)
         + card(f"<h2>E5: a risk score must only use the past</h2>"
                f"<p>A score built on clicks of the whole presentation reaches AUC {K['auc_leaky']}, but it reads the future. Limited to day 28, it falls to {K['auc_day28']}: the honest number.</p>"
                f"<p>The day-28 flag (bottom quarter of clicks in the cohort) catches learners who will not complete {auc.loc['day28_only', 'flagged_not_completed_share']:.0%} of the time, vs {auc.loc['day28_only', 'base_not_completed_share']:.0%} on average.</p>", "", PUB)
         + "</div>")
pages.append(page(3, f"One definition per KPI: three 'completion rates' ({K['legacy_completion_range']}) become one governed metric, and the risk score stops reading the future",
                  "MetricFlow semantic models and metrics in dbt/models/semantic/, the single source for BI, the MCP server and the metric dictionary.",
                  [PUB], body3, "docs/metric_dictionary.md · dbt/models/semantic/ · OULAD (CC BY 4.0)"))

# ---------------------------------------------------------------- page 4: self-service and AI access
trap_rows = [[t, int(n)] for t, n in traps.value_counts().head(5).items()]
sot = [["How many learners are active?", "fct_learner_activity_daily", "active_learners"],
       ["Did learners complete?", "fct_enrolments", "completion_rate"],
       ["Are seats used before renewal?", "fct_account_weekly", "seat_utilisation"],
       ["Which accounts need a call?", "fct_account_weekly", "accounts_at_risk"]]
body4 = ('<div class="grid3">'
         + img(CH["mcp_eval"], SIMT, f"25 questions; reference values from MetricFlow; correct = within 0.1%. Raw-table answers were written by hand, no language model was called.")
         + card("<h2>The MCP server: governed metrics only</h2><ul>"
                "<li>4 tools: <code>list_metrics</code>, <code>describe_metric</code>, <code>query_metric</code>, <code>list_datasets</code>.</li>"
                "<li>No raw tables, no free SQL: a question must name a governed metric and its declared dimensions.</li>"
                "<li>Read-only connection, bound parameters, row limit, every call logged.</li>"
                "<li>The same YAML feeds MetricFlow, LookML and the server: 25 of 25 server answers equal MetricFlow's.</li>"
                "<li>Limit: a real assistant can still pick the wrong metric; careful descriptions are part of the product.</li></ul>")
         + card("<h2>Why raw-table answers go wrong</h2>" + table(["Trap in the hand-written SQL", "Questions"], trap_rows)
                + f"<p class='note'>{K['raw_accuracy']} raw-table answers were right: simple counts and the governed formulas typed by hand.</p>", "", SIMT)
         + '</div><div class="grid3" style="flex:.62">'
         + card("<h2>LookML: same definitions in the BI tool</h2><p>3 explores (enrolments, learner activity, account weekly) on 4 views. Every visible measure repeats the semantic-layer description word for word, checked by <code>tests/test_lookml.py</code>.</p>"
                "<p class='note'>Syntax validated with the lkml parser, not executed in Looker (no account). Metabase or Omni: docs/bi_mapping.md.</p>")
         + card("<h2>Sources of truth, one line per question</h2>" + table(["Question", "Table", "Metric"], sot))
         + card(f"<h2>10 team requests, answered</h2><p>Product, Operations, Customer Success, Sales and Data Engineering asked 10 questions, rewritten as testable requirements ({req.hours_spent.sum():.0f} hours in total).</p>"
                "<p>Example R08 (Head of CS): 'Can my team ask an AI assistant safely?' &rarr; yes, through the MCP server, with the evaluation above as proof.</p>", "", SIMT)
         + "</div>")
pages.append(page(4, f"Self-service and AI access: through governed metrics, {K['mcp_accuracy']} answers are right; written straight on raw tables, {K['raw_accuracy']}",
                  "A read-only MCP server and LookML explores both read the semantic layer; a deterministic harness compares their answers with MetricFlow.",
                  [SIMT, PUB], body4, "mcp_server/ · tests/eval_mcp.py · lookml/ · docs/mcp_guide.md, docs/requests_log.md"))

# ---------------------------------------------------------------- page 5: accounts, cost, false alarm
acc17_ren = ren[ren.account_id == "ACC17"].iloc[0]
body5 = ('<div class="grid3">'
         + img(CH["simpson"], SIMT, "Seat utilisation = weekly active learners / seats, averaged over the year.")
         + img(CH["acc17"], SIMT, "Shaded: weeks when the account's only cohort was running.")
         + card(f"<h2>E4 and F1: read the mix and the calendar</h2>"
                f"<p><b>E4</b>: total utilisation moves from {K['util_total']}, yet <b>every plan falls</b>. The seat mix moved to Enterprise accounts, which use more seats. Report the plan view next to the total.</p>"
                f"<p><b>F1</b>: R10 flagged ACC17 at '-100%'. Its only cohort, BBB-2014B, ended on 23 September 2014 as planned: not churn. The governed alert counts only accounts with a running cohort. Over 2013-2015 the old rule raised {K['legacy_alerts']}, all for ACC17 after its planned end; the governed rule raises none.</p>"
                f"<p>Still worth a call: ACC17 renews on {acc17_ren.renewal_date} with {acc17_ren.utilisation_13w_before_renewal:.0%} of seats used in the 13 weeks before. That is a renewal conversation (next cohort?), not a churn alarm.</p>")
         + '</div><div class="grid3">'
         + img(CH["cost"], PUB, "Median of 3 runs, local DuckDB. Snowflake: same pattern, fewer bytes scanned; no credit figure is claimed.")
         + card(f"<h2>E6: cost and performance</h2>"
                f"<p>The legacy tile re-read the raw click file at every load ({cost.rows_scanned.iloc[0]:,} rows). The weekly account table answers the same question from {cost.rows_scanned.iloc[2]:,} rows: <b>{K['rows_read_cut']} fewer</b> (x{ratio_rows:,.0f}).</p>"
                "<p>The activity fact is incremental (only the last 7 days are reprocessed). A Snowflake credit estimate would be HYPOTHETICAL and depends on warehouse size and caching: docs/cost_and_performance.md.</p>")
         + img(CH["market"], PUB, f"France, 2025: {cpf25.loc['Remote', 'share_of_year']:.1%} of CPF files remote. Adults in training (2022): FR {eu['FR']}% vs EU {eu['EU27_2020']}%. Context only, no causal link.")
         + "</div>")
pages.append(page(5, f"Accounts, cost and a false alarm: utilisation rises in total but falls in every plan, ACC17's drop is a planned end, and the weekly tile reads {K['rows_read_cut']} fewer rows",
                  "SIMULATED accounts on PUBLIC activity; PUBLIC market context (Mon Compte Formation, Eurostat).",
                  [SIMT, PUB], body5, "Caisse des Dépôts (Licence Ouverte 2.0) · Eurostat trng_aes_100 · docs/cost_and_performance.md"))

# ---------------------------------------------------------------- page 6: methods, limits, AI note
src_rows = [["OULAD, UCI id 349", "learning events, results", "CC BY 4.0; Kuzilek, Hlosta, Zdrahal, Scientific Data 4, 170171 (2017)"],
            ["Mon Compte Formation, formations engagées", "French training market (server-side aggregates)", "Caisse des Dépôts, Licence Ouverte v2.0"],
            ["Eurostat trng_aes_100 (AES 2022)", "adult participation in training", "Eurostat, reuse with acknowledgement"],
            ["Nager.Date public holidays, GB 2013-2015", "holiday weeks", "open API"],
            ["Simulated layer, seed 42", "accounts, seats, requests, legacy queries, events", "fictional, labelled SIMULATED"]]
rerun = ["pip install -r requirements.txt", "python run_all.py", "cd dbt; dbt build --profiles-dir .", "python src/mf_reference.py", "python tests/eval_mcp.py"]
repo = [["dbt/", "models, tests, macros, semantic layer"], ["lookml/", "4 views, 3 explores"], ["mcp_server/", "read-only MCP server"],
        ["tests/", "MCP evaluation, LookML checks"], ["sql/", "analyses on the marts, cost queries"], ["src/", "collection, simulation, builders"],
        ["docs/", "dictionary, sources of truth, 30-60-90, cost, issues"], ["site/", "this PDF, dashboard, dbt docs"]]
body6 = ('<div class="grid-1-1-1"><div class="stack">'
         + card("<h2>Sources and licences</h2>" + table(["Source", "Use", "Terms"], src_rows)
                + f"<p class='note'>All read on {READ_ON}; files downloaded once and cached; at most one request per second; neutral User-Agent.</p>", "", PUB)
         + card("<h2>Repository map</h2>" + table(["Path", "Content"], repo))
         + '</div><div class="stack">'
         + card("<h2>Method</h2><ul class='small'>"
                "<li>dbt-duckdb: staging &rarr; intermediate &rarr; marts; generic and singular tests; static docs.</li>"
                "<li>MetricFlow semantic models and metrics; reference values from its Python API (the command line crashes when printing on Windows).</li>"
                "<li>LookML checked with lkml; MCP server with the official Python SDK, evaluated over stdio by a deterministic harness.</li>"
                "<li>Every key number computed once (data/output/key_numbers.json) and copied here and in the README.</li></ul>"
                "<h2 style='margin-top:10px'>How to re-run (repository root)</h2><ol class='small'>"
                + "".join(f"<li><code>{c}</code></li>" for c in rerun) + "</ol>")
         + card("<h2>Privacy and honesty rules</h2><ul class='small'>"
                "<li>No personal data: OULAD ids are pseudonymised at source and re-hashed; demographic columns were not loaded.</li>"
                "<li>Accounts are codes ACC01-ACC60 with generic sectors; requesters are roles only.</li>"
                "<li>Every visual is labelled PUBLIC DATA or SIMULATED; no cause is claimed for an observed change.</li>"
                f"<li>No {COMPANY} data, model or figure is reproduced; company facts come from the posting and SIRENE.</li></ul>")
         + '</div><div class="stack">'
         + card("<h2>Limits</h2><ul class='small'>"
                "<li>OULAD is a UK university (2013-2014), not a corporate LMS; the programme / cohort / account mapping is an assumption.</li>"
                "<li>Calendar dates are rebuilt by assumption (B = 1 February, J = 1 October).</li>"
                "<li>Accounts, seats and events are simulated: they carry the patterns we put in them.</li>"
                "<li>DuckDB stands in for Snowflake; LookML is not run in Looker; no Snowflake credit figure is claimed.</li>"
                "<li>Raw-table answers were written by hand; a real assistant may do better or worse.</li></ul>")
         + card(f"<h2>AI note</h2><p class='small'>{AI}</p>")
         + "</div></div>")
pages.append(page(6, "Methods, limits and AI note: every number is reproducible from public files or a seeded simulation, and every simulated item is labelled",
                  "Repository: dbt project, semantic layer, LookML, MCP server and its evaluation, SQL analyses, one notebook, business documents, dashboard.",
                  [PUB], body6, f"No {COMPANY} data · independent work"))

render(pages, TITLE)
