# First Analytics Engineer: 1, 3 and 6 months

The posting organises the role in three horizons. Each line names a deliverable that this study rehearses.

## Month 1: understand, secure, make the first metrics trustworthy (M1, M6)
| Goal | Deliverable | In this study |
|---|---|---|
| Map the sources and the current dashboards | inventory of sources, models, tiles and their owners | `dbt/models/sources.yml`, `dbt/models/legacy/` |
| Find where numbers disagree | list of competing definitions with their values | E1: 47.2%, 55.1%, 68.6% |
| Put tests where errors cost most | `unique`, `not_null`, `relationships` on every key; grain tests on facts | 65 dbt tests, E2 and E3 |
| Meet each team | 10 requests rewritten as testable requirements | `docs/requests_log.md` |

## Month 3: one source of truth and self-service (M1, M2, M3, M4)
| Goal | Deliverable | In this study |
|---|---|---|
| One definition per KPI, one owner | semantic layer + metric dictionary | `dbt/models/semantic/`, `docs/metric_dictionary.md` |
| Teams answer their own questions | BI explores on the marts, "which table for which question" page | `lookml/`, `docs/sources_of_truth.md` |
| Safe AI access to data | read-only MCP server on governed metrics, evaluated | `mcp_server/`, `tests/eval_mcp.py` (25/25 vs 8/25) |
| Shared good practice (with the analysts) | contributing guide, review checklist, data issues log | `docs/contributing.md`, `docs/data_issues_log.md` |

## Month 6: performance, reliability, cost (M5) and partnership (M6)
| Goal | Deliverable | In this study |
|---|---|---|
| Cheaper, faster dashboards (with data engineers) | incremental models, aggregates, query profiling | E6: 99.9% fewer rows read |
| Reliable alerts | alert rules with business context, tested | F1: ACC17 not escalated |
| Honest models | leakage checks on any score | E5: AUC 0.83 (leaky) vs 0.66 (day 28) |
| Explain simply | monthly metric review with each team; one page per metric | dashboard, report |

## Questions for the first week
- Which dashboards are used most, and which ones do teams distrust?
- Where does dbt run today (Cloud, Core, orchestrator) and how is it reviewed?
- What is Snowflake MCP already connected to, with which role?
- Who owns each KPI on the business side?
