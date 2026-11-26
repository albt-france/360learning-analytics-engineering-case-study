"""Reference values of the 25 evaluation questions, computed by MetricFlow on the dbt semantic layer
-> data/output/reference_values.csv.

The `mf query` command line computes the right result but crashes when printing it on Windows (a display bug of
dbt-metricflow 0.16.0, docs/data_issues_log.md), so the same engine is called through its Python API.
Run from the repository root after `dbt build`:  python src/mf_reference.py
"""
from __future__ import annotations

import contextlib
import io
import os
import sys
from pathlib import Path

import pandas as pd
import yaml

from common import OUT, ROOT

sys.stdout.reconfigure(encoding="utf-8")
ENTITY = {"enrolment": "enrolment", "learner_activity": "learner_activity", "account_week": "account_week"}


def main() -> None:
    os.chdir(ROOT / "dbt")
    os.environ["DBT_PROFILES_DIR"] = "."
    sys.path.insert(0, str(ROOT / "src"))
    import metrics_compiler as mc  # noqa: PLC0415
    from dbt_metricflow.cli.cli_configuration import CLIConfiguration  # noqa: PLC0415
    from metricflow.engine.metricflow_engine import MetricFlowQueryRequest  # noqa: PLC0415

    cfg = CLIConfiguration()
    with contextlib.redirect_stdout(io.StringIO()):
        cfg.setup()
    qs = yaml.safe_load((ROOT / "tests" / "eval_questions.yml").read_text(encoding="utf-8"))["questions"]
    rows = []
    for q in qs:
        c = q["call"]
        ent = ENTITY[mc.semantic_model_of(c["metric"])["name"]]
        where = []
        for d, v in (c.get("filters") or {}).items():
            lit = str(v) if isinstance(v, int) else f"'{v}'"
            where.append(f"{{{{ Dimension('{ent}__{d}') }}}} = {lit}")
        if c.get("start"):
            where.append(f"{{{{ TimeDimension('metric_time', 'day') }}}} >= '{c['start']}'")
        if c.get("end"):
            where.append(f"{{{{ TimeDimension('metric_time', 'day') }}}} <= '{c['end']}'")
        res = cfg.mf.query(MetricFlowQueryRequest.create(metric_names=[c["metric"]], where_constraints=where or None))
        vals = [r[-1] for r in res.result_df.rows]
        value = vals[0] if vals and vals[0] is not None else 0
        rows.append({"question_id": q["id"], "metric": c["metric"], "reference_value": value, "engine": "MetricFlow 0.16.0"})
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "reference_values.csv", index=False)
    print(f"{len(rows)} reference values from MetricFlow -> data/output/reference_values.csv")


if __name__ == "__main__":
    main()
