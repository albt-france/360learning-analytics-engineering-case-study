"""Small, documented translator: governed metric request -> one read-only SQL query on the marts.

It reads the SAME YAML as dbt and MetricFlow (dbt/models/semantic/*.yml), so a metric can only be defined once.
Used by the MCP server (mcp_server/server.py). tests/eval_mcp.py checks that its answers equal MetricFlow's.

Supported, on purpose, and nothing else:
  * simple metrics (count, count_distinct, sum, average) and ratio metrics of two simple metrics;
  * group_by on the categorical dimensions declared in the semantic model;
  * time_grain (day, week, month, quarter, year) on the semantic model's default time dimension;
  * filters: {dimension: value or [values]} (bound as parameters, never pasted into SQL), start / end dates.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
SEMANTIC = ROOT / "dbt" / "models" / "semantic"
AGG = {"count": "count({})", "count_distinct": "count(distinct {})", "sum": "sum({})", "average": "avg({})"}
GRAINS = ("day", "week", "month", "quarter", "year")


class MetricError(ValueError):
    """Raised for any request outside the governed catalogue (unknown metric, dimension, grain...)."""


def load() -> tuple[dict, dict]:
    sms, metrics = {}, {}
    for f in sorted(SEMANTIC.glob("*.yml")):
        doc = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        for sm in doc.get("semantic_models", []):
            sms[sm["name"]] = sm
        for m in doc.get("metrics", []):
            metrics[m["name"]] = m
    return sms, metrics


SMS, METRICS = load()
MEASURES = {ms["name"]: (sm_name, ms) for sm_name, sm in SMS.items() for ms in sm.get("measures", [])}


def _measure_of(metric_name: str) -> tuple[str, dict]:
    m = METRICS[metric_name]
    if m["type"] != "simple":
        raise MetricError(f"{metric_name} is not a simple metric")
    return MEASURES[m["type_params"]["measure"]]


def semantic_model_of(metric_name: str) -> dict:
    m = METRICS[metric_name]
    base = metric_name if m["type"] == "simple" else m["type_params"]["numerator"]
    return SMS[_measure_of(base)[0]]


def public_metrics() -> list[str]:
    return [n for n, m in METRICS.items() if not (m.get("meta") or {}).get("helper")]


def dimensions(metric_name: str) -> tuple[list[str], str]:
    sm = semantic_model_of(metric_name)
    cats = [d["name"] for d in sm["dimensions"] if d["type"] == "categorical"]
    return cats, sm["defaults"]["agg_time_dimension"]


def _expr(metric_name: str) -> str:
    m = METRICS[metric_name]
    if m["type"] == "simple":
        ms = _measure_of(metric_name)[1]
        return AGG[ms["agg"]].format(ms.get("expr") or ms["name"])
    if m["type"] == "ratio":
        num, den = m["type_params"]["numerator"], m["type_params"]["denominator"]
        return f"cast({_expr(num)} as double) / nullif(cast({_expr(den)} as double), 0)"
    raise MetricError(f"metric type {m['type']} not supported")


def compile_query(metric: str, group_by: list[str] | None = None, time_grain: str | None = None,
                  filters: dict[str, Any] | None = None, start: str | None = None, end: str | None = None,
                  limit: int = 500) -> tuple[str, list]:
    if metric not in public_metrics():
        raise MetricError(f"unknown metric '{metric}'. Call list_metrics.")
    cats, tdim = dimensions(metric)
    group_by, filters = list(group_by or []), dict(filters or {})
    for d in list(group_by) + list(filters):
        if d not in cats:
            raise MetricError(f"'{d}' is not a dimension of {metric}. Allowed: {', '.join(cats)}")
    if time_grain and time_grain not in GRAINS:
        raise MetricError(f"time_grain must be one of {GRAINS}")
    table = semantic_model_of(metric)["model"].split("'")[1]
    select = [f'"{d}"' for d in group_by]
    if time_grain:
        select.insert(0, f"cast(date_trunc('{time_grain}', \"{tdim}\") as date) as period")
    where, params = [], []
    for d, v in filters.items():
        vals = v if isinstance(v, list) else [v]
        where.append(f'"{d}" in ({", ".join("?" for _ in vals)})')
        params += vals
    if start:
        where.append(f'"{tdim}" >= cast(? as date)')
        params.append(start)
    if end:
        where.append(f'"{tdim}" <= cast(? as date)')
        params.append(end)
    keys = (["period"] if time_grain else []) + [f'"{d}"' for d in group_by]
    sql = (f"select {', '.join(select + [_expr(metric) + ' as value'])}\nfrom main.{table}"
           + (f"\nwhere {' and '.join(where)}" if where else "")
           + (f"\ngroup by {', '.join(keys)}\norder by {', '.join(keys)}" if keys else "")
           + f"\nlimit {int(min(limit, 5000))}")
    return sql, params


if __name__ == "__main__":
    print(public_metrics())
    print(compile_query("completion_rate", ["plan"], filters={"cohort_year": 2014}))
