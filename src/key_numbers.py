"""Compute every key number ONCE -> data/output/key_numbers.json (save_key_numbers). The README and the PDF copy
them word for word; the dashboard and the PDF read them from the file.
If data/_hidden_truth.csv exists (local only), also compare what was planted with what the tests found.
Run from the repository root:  python src/key_numbers.py
"""
from __future__ import annotations

import sys

import duckdb
import pandas as pd

from common import DATA, OUT, ROOT, save_key_numbers

sys.stdout.reconfigure(encoding="utf-8")


def pct(x: float, d: int = 1) -> str:
    return f"{x * 100:.{d}f}%"


def main() -> None:
    t = pd.read_csv(OUT / "tests.csv")
    dbt = t[~t.test.str.startswith("X")]
    defs = pd.read_csv(OUT / "completion_definitions.csv").set_index("ord")
    legacy = defs.loc[[1, 2, 3], "value"]
    cost = pd.read_csv(OUT / "cost_benchmark.csv")
    ev = pd.read_csv(OUT / "mcp_eval.csv")
    auc = pd.read_csv(OUT / "at_risk_eval.csv").set_index("variant")
    util = pd.read_csv(OUT / "seat_utilisation_plan_year.csv").set_index(["plan", "contract_year"])
    alerts = pd.read_csv(OUT / "alerts.csv")
    k = {
        "dbt_tests": f"{int(dbt.passed.sum())}/{len(dbt)}",
        "legacy_completion_range": f"{pct(legacy.min())} to {pct(legacy.max())}",
        "governed_completion": pct(defs.loc[4, "value"]),
        "rows_read_cut": pct(1 - cost.rows_scanned.iloc[2] / cost.rows_scanned.iloc[0]),
        "mcp_accuracy": f"{int(ev.mcp_correct.sum())}/25",
        "raw_accuracy": f"{int(ev.raw_correct.sum())}/25",
        "auc_leaky": f"{auc.loc['leaky_full_presentation', 'auc']:.2f}",
        "auc_day28": f"{auc.loc['day28_only', 'auc']:.2f}",
        "util_total": f"{pct(util.loc[('All plans', 2013), 'seat_utilisation'])} to {pct(util.loc[('All plans', 2014), 'seat_utilisation'])}",
        "legacy_alerts": f"{int(alerts.naive_drop_flag.sum())} legacy alerts",
    }
    save_key_numbers(k)
    for kk, v in k.items():
        print(f"  {kk}: {v}")
    truth_file = DATA / "_hidden_truth.csv"
    if truth_file.exists():
        check_truth(pd.read_csv(truth_file), t)


def check_truth(truth: pd.DataFrame, tests: pd.DataFrame) -> None:
    """Planted (hidden truth) vs found: each event needs a passing test named after it; for the two events tied to
    an entity, the entity located in the warehouse must be the planted one (E2 is located inside dbt test e2_)."""
    con = duckdb.connect(str(ROOT / "warehouse" / "learning.duckdb"), read_only=True)
    acc17 = con.sql("select distinct account_id from fct_account_weekly where naive_drop_flag and not is_at_risk").fetchall()
    con.close()
    tr = truth.set_index("event")
    out = []
    for ev in tr.index:
        sel = tests[tests.test.str.startswith(ev + " ")]
        out.append(f"{ev} {'found' if len(sel) and sel.passed.all() else 'MISSED'}")
    f1 = bool(tests[tests.test.str.startswith("F1 ")].passed.all())
    e8_ok = [r[0] for r in acc17] == [tr.loc["E8", "entity"]]
    print("hidden truth vs found:", ", ".join(out), f"| F1 not escalated: {f1} | E8 entity matches: {e8_ok}")


if __name__ == "__main__":
    main()
