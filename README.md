# Trusted learning metrics for self-service: dbt, a semantic layer and an MCP server

**[Read the report (PDF)](https://albt-france.github.io/360learning-analytics-engineering-case-study/report/analytics_engineering_case_study.pdf) · [Open the interactive dashboard](https://albt-france.github.io/360learning-analytics-engineering-case-study/dashboard/) · [Browse the dbt docs](https://albt-france.github.io/360learning-analytics-engineering-case-study/dbt-docs/)**

<sub>Repository copies: [site/report/analytics_engineering_case_study.pdf](site/report/analytics_engineering_case_study.pdf) · [site/dashboard/index.html](site/dashboard/index.html) · [site/dbt-docs/index.html](site/dbt-docs/index.html)</sub>

**Public learning-platform data used as a stand-in. No 360Learning data.**

An Analytics Engineer case study. A first Analytics Engineer joins the data team of a learning-platform (LMS) vendor.
Teams quote three definitions of "completion rate", dashboards are slow, and people want to ask questions themselves,
including through AI. How do you build reliable datasets and KPIs, one semantic layer that serves BI **and** an MCP
server, and prove that the answers are right, cheaper and easy to understand?

It uses real public data (OULAD learning events, French Mon Compte Formation training files, Eurostat adult-learning
survey, UK public holidays) and a **simulated** B2B layer (60 customer accounts, seats, requests, legacy queries,
8 hidden events), labelled PUBLIC DATA or SIMULATED on every visual. OULAD comes from a UK university (2013-2014), not
a corporate LMS: reading a module as a programme, a presentation as a cohort and each learner as part of a customer
account is a **modelling assumption** ([docs/assumptions.md](docs/assumptions.md)).

## Four key results
1. **Trusted datasets (public data).** 65/65 dbt tests pass on every build: keys, grain, relations, accepted values, plus one test per planted event. They catch a replayed load (2,375 duplicated click rows) and a fan-out join that counted 180,662 enrolments instead of 32,593.
2. **One definition per KPI (public data).** Three legacy "completion rates" (47.2% to 68.6%) become one governed metric, 52.2% of started enrolments; the two other formulas are renamed, not lost. A risk score that read the whole presentation reached AUC 0.83; limited to what is known on day 28 it is 0.66, the honest number.
3. **AI self-service (simulated answers).** Through the read-only MCP server on governed metrics, 25/25 answers equal the MetricFlow reference; hand-written SQL straight on raw tables gets 8/25 (fan-out, withdrawn learners counted as active, old definitions).
4. **Cost and context (public + simulated).** The weekly-actives tile reads 99.9% fewer rows from modelled tables. Seat utilisation moves from 54.3% to 55.1% in total while every plan falls (Simpson's paradox), and the old alert rule raised 4 legacy alerts, all for ACC17 after its only cohort ended as planned: not churn.

## Lineage
```mermaid
flowchart LR
  A[OULAD CSV files] --> S[staging views<br/>casts, hashed keys,<br/>column whitelist, replay dedup]
  B[CPF, Eurostat, holidays] --> S
  C[simulated accounts,<br/>seats, mapping] --> S
  S --> I[intermediate views<br/>grain fixed before keys]
  I --> M[marts<br/>dims, fct_enrolments,<br/>fct_learner_activity_daily incremental,<br/>fct_account_weekly]
  M --> SL[semantic layer<br/>MetricFlow, 11 metrics]
  SL --> L[LookML explores]
  SL --> P[MCP server<br/>read-only, 4 tools]
```

## What is in the repository
| Path | Content |
|---|---|
| `dbt/` | dbt project (dbt-duckdb): 14 staging, 2 intermediate, 12 mart models (including the time spine and one report table), 3 legacy views kept for comparison; generic tests and singular tests `e1_`..`e8_`, `f1_`; `models/semantic/` (MetricFlow semantic models and metrics); `profiles.yml` with a relative path and a commented Snowflake target (never executed). |
| `lookml/` | Looker model, 3 explores, 4 views; measures repeat the semantic-layer descriptions word for word. **Syntax validated with `lkml`, not executed in Looker** (no account). |
| `mcp_server/` | Read-only MCP server: `list_metrics`, `describe_metric`, `query_metric`, `list_datasets`. |
| `tests/` | `eval_mcp.py` (25-question evaluation, no language model), `eval_questions.yml`, `test_lookml.py`. |
| `sql/` | Analyses on the marts (cohort retention, funnel, completion, risk, seats, alerts, market, evaluation) and `99_tests.sql`; `cost_explain.sql` for E6. |
| `src/` | Collection (polite, cached), simulation (seed 42), metric compiler, MetricFlow references, SQL runner, cost benchmark, dashboard, PDF. |
| `notebooks/` | One executed notebook: sources, models, tests, metrics, the 8 events, the MCP evaluation. |
| `docs/` | Metric dictionary, sources of truth, 30-60-90 plan, requests log, cost and performance, BI mapping, MCP guide, data issues log, assumptions, sources, contributing. |
| `data/public/`, `data/sim/`, `data/output/` | Small derived public tables, simulated data, outputs and `key_numbers.json`. |
| `site/` | GitHub Pages: report, dashboard, static dbt docs. |

## Methods
- **dbt** (DuckDB as the warehouse: same analytical SQL as Snowflake, the adapter is swappable): staging views (types, `?` -> NULL, re-hashed learner key, explicit column list, de-duplication of a replayed load), intermediate views (grain fixed before any key), marts as tables, the 5.4M-row activity fact as an incremental model.
- **Semantic layer**: MetricFlow semantic models and 11 public metrics, each with a one-sentence description and an owner. Reference values come from the MetricFlow engine through its Python API (the `mf query` command computes the result but crashes when printing it on Windows).
- **MCP server**: official Python SDK; it compiles a governed metric request into one read-only SQL query from the same YAML (`src/metrics_compiler.py`). A deterministic harness calls it over stdio and compares every answer with MetricFlow.
- **Events**: 8 hidden events were planted in the simulated layer, then found by tests named after them (`E1`..`E8`, `F1`), and checked against the hidden truth with a script before publishing.
- Every key number is computed once (`data/output/key_numbers.json`) and copied here and in the PDF.

AI-assisted workflow: I used Claude, mainly to write scripts faster. I drove the project: I defined the questions, chose and validated the data sources, made the analytical decisions and checked every result.

## How to re-run
From the repository root (Windows or Linux, Python 3.10+, Microsoft Edge for the PDF), in this order:

```
pip install -r requirements.txt
python run_all.py                      # download (cached), simulate, dbt build, MetricFlow, MCP evaluation, outputs, docs, dashboard, PDF
cd dbt && dbt build --profiles-dir .   # models and tests only (the E7 test needs the evaluation: dbt test --select tag:post_eval)
cd .. && python src/mf_reference.py    # MetricFlow reference values (the Python API of `mf query`)
python tests/eval_mcp.py               # MCP evaluation: 25 questions, raw-table vs MCP
```
`python run_all.py --skip-download` reuses the cached files; `--from N` restarts at step N. The OULAD zip (47 MB) is
downloaded once into `data/raw/` (not in the repository).

## Sources and licences
| Source | Use | Terms |
|---|---|---|
| OULAD, Open University Learning Analytics Dataset (UCI id 349) | learning events, results, assessments | CC BY 4.0; Kuzilek, Hlosta, Zdrahal, *Scientific Data* 4, 170171 (2017) |
| Mon Compte Formation, formations engagées (Caisse des Dépôts, DGEFP) | French training market by delivery mode and domain (server-side aggregates) | Licence Ouverte v2.0 |
| Eurostat Adult Education Survey, `trng_aes_100` (2022) | participation of 25-64 year olds in training, France vs EU27 | Eurostat reuse policy |
| Nager.Date public holidays (GB, 2013-2015) | holiday weeks | open API |
| SIRENE and the public job posting | company facts and the role's missions (as stated) | public |

All sources were read on 26/11/2026; details and pitfalls in [docs/sources.md](docs/sources.md). Demographic columns of OULAD were not loaded.

## Limits
- OULAD is a UK university in 2013-2014, not a corporate LMS; the programme / cohort / account mapping and the calendar dates (1 February, 1 October) are assumptions.
- Accounts, seats, requests, legacy queries and events are simulated: they carry the patterns that were put in them.
- DuckDB stands in for Snowflake; LookML is not run in Looker; no Snowflake credit figure is claimed (method in [docs/cost_and_performance.md](docs/cost_and_performance.md)).
- Raw-table answers were written by hand to show typical traps; a real assistant may do better or worse. No cause is claimed for any observed change.

## AI note
The study calls no language model: the MCP server is tested by a deterministic harness, and the raw-table answers were written by hand. See the Methods section for how AI assistance was used to write the code.

---
Independent case study based on public data · not affiliated with or endorsed by 360Learning
