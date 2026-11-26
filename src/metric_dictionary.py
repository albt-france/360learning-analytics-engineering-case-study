"""Write docs/metric_dictionary.md from the semantic layer (dbt/models/semantic/*.yml) with reference values
computed by the same compiler as the MCP server. Run from the repository root:  python src/metric_dictionary.py
"""
from __future__ import annotations

import duckdb

import metrics_compiler as mc
from common import ROOT

FILTERS = {
    "active_learners": "clicks made after the learner's unregistration day are excluded",
    "completion_rate": "denominator = started enrolments (not unregistered on or before day 0)",
    "pass_rate_among_assessed": "denominator = enrolments with a result other than Withdrawn",
    "pass_rate_excluding_distinction": "numerator = Pass only",
    "withdrawal_rate": "numerator = Withdrawn among started enrolments",
    "avg_days_to_complete": "completers only; day of the last assessed submission",
    "seat_utilisation": "dense weeks: weeks without activity count as 0",
    "content_engagement": "clicks and learner-days before unregistration",
    "at_risk_learners": "only enrolments still active on day 28; threshold computed within each cohort",
    "accounts_at_risk": "at least 10 active learner-weeks in the previous 4 weeks; a cohort must be running",
}
EXCEPTIONS = {
    "completion_rate": "93 Withdrawn enrolments have no unregistration date: they count as started and not completed.",
    "accounts_at_risk": "A drop after the planned end of a programme is not counted (ACC17, F1).",
    "seat_utilisation": "Seats are SIMULATED; 2015 weeks reuse 2014 seats.",
    "active_learners": "Activity from day -25 (before the start) counts.",
}


def main() -> None:
    con = duckdb.connect(str(ROOT / "warehouse" / "learning.duckdb"), read_only=True)
    lines = ["# Metric dictionary", "",
             "Generated from `dbt/models/semantic/` by `src/metric_dictionary.py`: the same definitions feed MetricFlow, "
             "the LookML views and the MCP server. Reference values are over the whole dataset (PUBLIC DATA activity; "
             "account metrics use SIMULATED accounts and seats).", ""]
    for name in mc.public_metrics():
        m = mc.METRICS[name]
        sql, params = mc.compile_query(name)
        val = con.execute(sql, params).fetchone()[0]
        shown = f"{val:.1%}" if m["type"] == "ratio" and name not in ("content_engagement",) else f"{val:,.2f}".rstrip("0").rstrip(".")
        cats, tdim = mc.dimensions(name)
        meta = m.get("meta") or {}
        if m["type"] == "ratio":
            formula = f"`{m['type_params']['numerator']}` / `{m['type_params']['denominator']}`"
        else:
            ms = mc.MEASURES[m["type_params"]["measure"]][1]
            formula = f"{ms['agg']}(`{ms.get('expr') or ms['name']}`)"
        lines += [f"## {m.get('label', name)} (`{name}`)", "",
                  f"- **In one sentence**: {m['description']}",
                  f"- **Formula**: {formula}",
                  f"- **Grain / table**: {meta.get('grain', '')} · `{mc.semantic_model_of(name)['model'].split(chr(39))[1]}`",
                  f"- **Time dimension**: `{tdim}` · **group by**: {', '.join(f'`{c}`' for c in cats)}",
                  f"- **Filters built in**: {FILTERS.get(name, 'none')}",
                  f"- **Exceptions**: {EXCEPTIONS.get(name, 'none')}",
                  f"- **Owner**: {meta.get('owner', '')}",
                  f"- **Reference value (all data)**: {shown}", ""]
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "metric_dictionary.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"docs/metric_dictionary.md: {len(mc.public_metrics())} metrics")


if __name__ == "__main__":
    main()
