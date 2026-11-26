"""Read-only MCP server over the governed metrics of the learning warehouse.

Tools: list_metrics, describe_metric, query_metric, list_datasets. There is no tool for raw tables or free SQL:
every answer goes through a metric defined once in dbt/models/semantic/ (the same definitions as MetricFlow and LookML).
Guardrails: read-only DuckDB connection, parameters bound (never pasted into SQL), whitelisted dimensions, row limit,
every call logged to logs/mcp_queries.jsonl (ignored by Git).

Run (stdio):  python mcp_server/server.py      Configuration for an MCP client: docs/mcp_guide.md
"""
from __future__ import annotations

import json
import sys
import time
from datetime import date, datetime
from pathlib import Path
from typing import Any

import duckdb
from mcp.server.mcpserver import MCPServer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import metrics_compiler as mc  # noqa: E402

DB = ROOT / "warehouse" / "learning.duckdb"
LOG = ROOT / "logs" / "mcp_queries.jsonl"
MAX_ROWS = 500

DATASETS = [
    {"table": "fct_enrolments", "grain": "one enrolment (learner x cohort)",
     "use_for": "completion, withdrawal, time to complete, day-28 risk", "teams": "Operations, Product, CS"},
    {"table": "fct_learner_activity_daily", "grain": "learner x cohort x day x content type",
     "use_for": "active learners, engagement by content type", "teams": "Product"},
    {"table": "fct_account_weekly", "grain": "account x week",
     "use_for": "seat utilisation, renewals, account alerts", "teams": "Customer Success, Sales"},
    {"table": "dim_account / dim_cohort / dim_program / dim_content / dim_date", "grain": "one row per entity",
     "use_for": "labels and filters", "teams": "all"},
]

server = MCPServer(name="learning-metrics", instructions=(
    "Answer questions about learning activity with GOVERNED metrics only. Call list_metrics first, then "
    "describe_metric to read the definition, then query_metric. Raw tables are not available. Data: public OULAD "
    "activity (stand-in for LMS events) and SIMULATED customer accounts."))


def _log(tool: str, args: dict, rows: int | None, error: str | None, ms: float) -> None:
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": datetime.now().isoformat(timespec="seconds"), "tool": tool, "args": args,
                            "rows": rows, "error": error, "ms": round(ms, 1)}) + "\n")


def _clean(v: Any) -> Any:
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    if isinstance(v, float):
        return round(v, 6)
    return v


@server.tool()
def list_metrics() -> list[dict]:
    """List the governed metrics with a one-sentence definition. Start here."""
    t = time.time()
    out = [{"metric": n, "label": mc.METRICS[n].get("label"), "definition": mc.METRICS[n].get("description")}
           for n in mc.public_metrics()]
    _log("list_metrics", {}, len(out), None, (time.time() - t) * 1000)
    return out


@server.tool()
def describe_metric(metric: str) -> dict:
    """Definition, owner, grain, allowed group_by / filter dimensions and time dimension of one metric."""
    t = time.time()
    if metric not in mc.public_metrics():
        _log("describe_metric", {"metric": metric}, None, "unknown metric", (time.time() - t) * 1000)
        raise ValueError(f"unknown metric '{metric}'. Call list_metrics.")
    cats, tdim = mc.dimensions(metric)
    m = mc.METRICS[metric]
    out = {"metric": metric, "label": m.get("label"), "definition": m.get("description"), "type": m["type"],
           "owner": (m.get("meta") or {}).get("owner"), "grain": (m.get("meta") or {}).get("grain"),
           "dimensions": cats, "time_dimension": tdim, "time_grains": list(mc.GRAINS),
           "source_table": mc.semantic_model_of(metric)["model"].split("'")[1]}
    _log("describe_metric", {"metric": metric}, 1, None, (time.time() - t) * 1000)
    return out


@server.tool()
def query_metric(metric: str, group_by: list[str] | None = None, time_grain: str | None = None,
                 filters: dict[str, Any] | None = None, start: str | None = None, end: str | None = None) -> dict:
    """Compute a governed metric. group_by and filters accept only the metric's dimensions (see describe_metric);
    filters = {dimension: value or [values]}; start / end (YYYY-MM-DD) bound the metric's time dimension."""
    t = time.time()
    args = {"metric": metric, "group_by": group_by, "time_grain": time_grain, "filters": filters, "start": start, "end": end}
    try:
        sql, params = mc.compile_query(metric, group_by, time_grain, filters, start, end, limit=MAX_ROWS)
        con = duckdb.connect(str(DB), read_only=True)
        try:
            cur = con.execute(sql, params)
            cols = [d[0] for d in cur.description]
            rows = [dict(zip(cols, map(_clean, r))) for r in cur.fetchall()]
        finally:
            con.close()
    except Exception as exc:  # noqa: BLE001
        _log("query_metric", args, None, str(exc)[:200], (time.time() - t) * 1000)
        raise
    _log("query_metric", args, len(rows), None, (time.time() - t) * 1000)
    return {"metric": metric, "definition": mc.METRICS[metric].get("description"), "rows": rows,
            "row_limit": MAX_ROWS, "sql": sql}


@server.tool()
def list_datasets() -> list[dict]:
    """Recommended sources of truth: which table answers which kind of question (read-only)."""
    _log("list_datasets", {}, len(DATASETS), None, 0)
    return DATASETS


if __name__ == "__main__":
    server.run("stdio")
