"""LookML checks with the `lkml` parser (no Looker instance is used):
  * every .lkml file parses;
  * every measure description that has a semantic-layer twin is identical to the metric description
    (one definition shared by BI and the MCP server);
  * every explore joins only views that exist; every view has a primary key.
Run from the repository root:  python tests/test_lookml.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import lkml
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding="utf-8")


def main() -> int:
    metrics = {m["name"]: m for m in yaml.safe_load((ROOT / "dbt/models/semantic/metrics.yml").read_text(encoding="utf-8"))["metrics"]}
    views, explores, errors, checked = {}, [], [], 0
    for f in sorted((ROOT / "lookml").rglob("*.lkml")):
        doc = lkml.load(f.read_text(encoding="utf-8"))
        for v in doc.get("views", []):
            views[v["name"]] = v
        explores += doc.get("explores", [])
    for name, v in views.items():
        if not any(d.get("primary_key") == "yes" for d in v.get("dimensions", [])):
            errors.append(f"view {name}: no primary key")
        for m in v.get("measures", []):
            if m["name"] in metrics and not m.get("hidden"):
                checked += 1
                if m.get("description", "").strip() != metrics[m["name"]]["description"].strip():
                    errors.append(f"{name}.{m['name']}: description differs from the semantic layer")
    for e in explores:
        for j in [e] + e.get("joins", []):
            if j["name"] not in views:
                errors.append(f"explore {e['name']}: unknown view {j['name']}")
    print(f"LookML: {len(views)} views, {len(explores)} explores parsed; {checked} measures match the semantic layer")
    for e in errors:
        print("  FAIL", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
