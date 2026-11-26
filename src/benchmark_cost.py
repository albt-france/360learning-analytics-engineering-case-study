"""Event E6: measure the cost of the "weekly active learners" tile before and after modelling.
Runs each query of sql/cost_explain.sql 3 times (median wall time) and once with EXPLAIN ANALYZE (rows read by the
scans) -> data/output/cost_benchmark.csv. Local DuckDB timings on one laptop; the Snowflake credit estimate in
docs/cost_and_performance.md is HYPOTHETICAL and labelled as such.
Run from the repository root:  python src/benchmark_cost.py
"""
from __future__ import annotations

import os
import re
import statistics
import sys
import time

import duckdb
import pandas as pd

from common import OUT, ROOT

sys.stdout.reconfigure(encoding="utf-8")


def rows_scanned(con: duckdb.DuckDBPyConnection, sql: str) -> int:
    con.execute("PRAGMA enable_profiling = 'json'")
    plan = con.execute("EXPLAIN ANALYZE " + sql).fetchall()[0][1]
    con.execute("PRAGMA disable_profiling")
    # sum the cardinality of every scan operator (table scans and CSV reads)
    total = 0
    for m in re.finditer(r'"operator_name":\s*"(?:TABLE_SCAN|READ_CSV[^"]*|SEQ_SCAN[^"]*)"[^{}]*?"operator_cardinality":\s*(\d+)', plan):
        total += int(m.group(1))
    if total == 0:  # profiler format differs between versions: fall back to the largest cardinality
        total = max((int(x) for x in re.findall(r'"operator_cardinality":\s*(\d+)', plan)), default=0)
    return total


def main() -> None:
    os.chdir(ROOT / "dbt")
    text = (ROOT / "sql" / "cost_explain.sql").read_text(encoding="utf-8")
    queries = [(m.group(1).strip(), m.group(2).strip().rstrip(";"))
               for m in re.finditer(r"-- query: ([^\n]*)\n(.*?)(?=\n-- query:|\Z)", text, re.S)]
    con = duckdb.connect("../warehouse/learning.duckdb", read_only=True)
    out = []
    for label, sql in queries:
        times = []
        for _ in range(3):
            t = time.perf_counter()
            con.execute(sql).fetchall()
            times.append(time.perf_counter() - t)
        out.append({"query": label, "median_seconds": round(statistics.median(times), 3), "rows_scanned": rows_scanned(con, sql)})
        print(out[-1])
    pd.DataFrame(out).to_csv(OUT / "cost_benchmark.csv", index=False)


if __name__ == "__main__":
    main()
