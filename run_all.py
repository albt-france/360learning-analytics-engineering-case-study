"""Rebuild everything, in order, from the repository root:  python run_all.py   (about 5 minutes)

 1. download the public sources (cached in data/raw/)        8. dbt test for the post-evaluation test (E7)
 2. simulate the B2B layer (seed 42)                          9. SQL analyses + test table (data/output/)
 3. write the raw-table answers (SIMULATED)                  10. cost benchmark (E6)
 4. dbt build (models + tests, without E7)                   11. key numbers (+ hidden-truth check), metric dictionary
 5. reference values with MetricFlow                         12. static dbt docs -> site/dbt-docs/
 6. MCP evaluation over the real MCP protocol                13. LookML syntax check
 7. (results loaded into the warehouse)                      14. dashboard and PDF
                                                             15. notebook, executed end to end
Options: --skip-download (use data/raw as is), --from N (start at step N).
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
DBT = ROOT / "dbt"
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8", "DBT_PROFILES_DIR": "."}


def run(cmd: list[str], cwd: Path = ROOT, log: str | None = None) -> None:
    print(">", " ".join(cmd), flush=True)
    if log:
        with open(ROOT / "warehouse" / log, "w", encoding="utf-8") as f:
            r = subprocess.run(cmd, cwd=cwd, env=ENV, stdout=f, stderr=subprocess.STDOUT)
        tail = [ln for ln in (ROOT / "warehouse" / log).read_text(encoding="utf-8", errors="replace").splitlines()
                if any(k in ln for k in ("ERROR", "FAIL", "PASS=", "WARN="))]
        print("  " + "\n  ".join(tail[-5:]))
    else:
        r = subprocess.run(cmd, cwd=cwd, env=ENV)
    if r.returncode:
        sys.exit(f"step failed: {' '.join(cmd)}")


def keep_results(name: str) -> None:
    shutil.copy(DBT / "target" / "run_results.json", ROOT / "warehouse" / f"run_results_{name}.json")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-download", action="store_true")
    ap.add_argument("--from", dest="start", type=int, default=1)
    a = ap.parse_args()
    (ROOT / "warehouse").mkdir(exist_ok=True)
    dbt = [str(Path(PY).with_name("Scripts") / "dbt") if (Path(PY).with_name("Scripts") / "dbt.exe").exists() else "dbt"]
    steps = {
        1: lambda: None if a.skip_download else run([PY, "src/download_public.py"]),
        2: lambda: run([PY, "src/simulate_accounts.py"]),
        3: lambda: run([PY, "src/raw_table_answers.py"]),
        4: lambda: (run(dbt + ["build", "--exclude", "tag:post_eval", "--full-refresh"], DBT, "dbt_build.log"), keep_results("build")),
        5: lambda: run([PY, "src/mf_reference.py"]),
        6: lambda: run([PY, "tests/eval_mcp.py"]),
        7: lambda: None,
        8: lambda: (run(dbt + ["test", "--select", "tag:post_eval"], DBT, "dbt_post_eval.log"), keep_results("post_eval")),
        9: lambda: run([PY, "src/run_sql.py"]),
        10: lambda: run([PY, "src/benchmark_cost.py"]),
        11: lambda: (run([PY, "src/key_numbers.py"]), run([PY, "src/metric_dictionary.py"])),
        12: lambda: (run(dbt + ["docs", "generate", "--static"], DBT, "dbt_docs.log"), run([PY, "src/publish_dbt_docs.py"])),
        13: lambda: run([PY, "tests/test_lookml.py"]),
        14: lambda: (run([PY, "src/build_dashboard.py"]), run([PY, "src/build_pdf.py"])),
        15: lambda: run([PY, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace", "learning_metrics.ipynb"],
                        ROOT / "notebooks"),
    }
    for n in sorted(steps):
        if n >= a.start:
            print(f"\n=== step {n}")
            steps[n]()
    print("\nall steps done")


if __name__ == "__main__":
    main()
