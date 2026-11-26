"""Run sql/NN_*.sql in order with DuckDB on the dbt warehouse (attached read-only), export every out_* table to
data/output/<name>.csv, then sql/99_tests.sql (table `tests`: test, passed, detail) to data/output/tests.csv.
dbt test results (warehouse/run_results_*.json, copied by run_all.py after each dbt command) are loaded first, so
tests.csv lists every dbt test: E1..E8 and F1 (singular tests) and K.. (generic tests on keys and grain).
Exit code 1 if any test fails. Run from the repository root:  python src/run_sql.py
"""
from __future__ import annotations

import json
import os
import re
import sys

import duckdb
import pandas as pd

from common import OUT, ROOT

sys.stdout.reconfigure(encoding="utf-8")


def dbt_results() -> pd.DataFrame:
    rows = {}
    for f in sorted((ROOT / "warehouse").glob("run_results_*.json")):
        for r in json.loads(f.read_text(encoding="utf-8"))["results"]:
            uid = r["unique_id"]
            if not uid.startswith("test."):
                continue
            name = uid.split(".")[2]
            m = re.match(r"([ef])(\d)_(.*)", name)
            test = f"{m.group(1).upper()}{m.group(2)} {m.group(3).replace('_', ' ')}" if m else f"K {name}"
            rows[test] = {"test": test, "passed": r["status"] == "pass",
                          "detail": f"dbt {r['status']}, {r.get('failures') or 0} failing rows"}
    return pd.DataFrame(sorted(rows.values(), key=lambda x: x["test"]))


def main() -> int:
    os.chdir(ROOT / "dbt")  # legacy views read the raw files with paths relative to dbt/
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("ATTACH '../warehouse/learning.duckdb' AS learning (READ_ONLY)")
    con.execute("SET search_path = 'memory.main,learning.main'")
    res_df = dbt_results()
    if res_df.empty:
        print("no dbt test results in warehouse/ (run dbt build first, through run_all.py)")
        return 1
    con.register("dbt_results_df", res_df)
    con.execute("CREATE TABLE dbt_results AS SELECT * FROM dbt_results_df")
    for f in sorted((ROOT / "sql").glob("[0-9][0-9]_*.sql")):
        try:
            con.execute(f.read_text(encoding="utf-8"))
        except duckdb.Error as exc:
            print("ERROR in", f.name, "->", str(exc)[:300])
            return 1
        print("ran", f.name)
    tables = [r[0] for r in con.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_catalog = 'memory' AND table_name LIKE 'out_%' ORDER BY 1").fetchall()]
    for t in tables:
        con.execute(f"COPY memory.main.{t} TO '{(OUT / (t[4:] + '.csv')).as_posix()}' (HEADER)")
    print("exported", len(tables), "tables to data/output/")
    res = con.execute("SELECT test, passed, detail FROM memory.main.tests ORDER BY test").fetchall()
    failed = [r for r in res if not r[1]]
    print(f"tests: {len(res) - len(failed)}/{len(res)} passed")
    for r in failed:
        print("  FAIL", r[0], "|", r[2])
    con.execute(f"COPY memory.main.tests TO '{(OUT / 'tests.csv').as_posix()}' (HEADER)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
