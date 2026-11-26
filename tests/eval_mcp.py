"""Deterministic evaluation of the MCP server (event E7). No language model is called.

For each of the 25 questions of tests/eval_questions.yml:
  (a) run the hand-written SIMULATED raw-table answer (data/sim/ai_raw_answers.csv) on raw views of the source files;
  (b) call the MCP server's query_metric tool over the real MCP protocol (stdio), with the hand-written mapping;
  (c) compare both with the MetricFlow reference value (data/output/reference_values.csv).
Correct = within 0.1% (relative) of the reference. Writes data/output/mcp_eval.csv and loads it into the warehouse
(table mcp_eval_results) so that the dbt test e7_ can check it.
Run from the repository root:  python tests/eval_mcp.py
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import duckdb
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding="utf-8")
O, S = (ROOT / "data" / "raw" / "oulad").as_posix(), (ROOT / "data" / "sim").as_posix()
TOL = 1e-3


def raw_connection() -> duckdb.DuckDBPyConnection:
    c = duckdb.connect()
    c.execute(f"""
    create macro cal_date(pres, d) as (cast(substr(pres, 1, 4) || case right(pres, 1) when 'B' then '-02-01' else '-10-01' end as date)
                                       + cast(d as integer));
    create view raw_student_info as select code_module, code_presentation, id_student, num_of_prev_attempts, studied_credits, final_result
      from read_csv('{O}/studentInfo.csv', all_varchar=true);
    create view raw_registration as select * from read_csv('{O}/studentRegistration.csv', all_varchar=true);
    create view raw_clicks as select * from read_csv('{O}/studentVle.csv', all_varchar=true)
      union all select code_module, code_presentation, id_student, id_site, date, sum_click from read_csv('{S}/vle_replay_batch.csv', all_varchar=true);
    create view raw_content as select * from read_csv('{O}/vle.csv', all_varchar=true);
    create view raw_assessments as select * from read_csv('{O}/assessments.csv', all_varchar=true);
    create view raw_submissions as select * from read_csv('{O}/studentAssessment.csv', all_varchar=true);
    create view sim_accounts as select * from read_csv('{S}/accounts.csv');
    create view sim_seats as select * from read_csv('{S}/account_seats.csv');
    create view sim_map as select * from read_csv('{S}/learner_account_map.csv');
    """)
    return c


async def mcp_answers(calls: list[dict]) -> tuple[list, list]:
    from mcp import Client, StdioServerParameters  # noqa: PLC0415
    params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "mcp_server" / "server.py")], cwd=str(ROOT))
    out = []
    async with Client(params) as client:
        tools = sorted(t.name for t in (await client.list_tools()).tools)
        for c in calls:
            res = await client.call_tool("query_metric", c)
            data = res.structured_content if getattr(res, "structured_content", None) else json.loads(res.content[0].text)
            data = data.get("result", data)
            rows = data["rows"]
            out.append(rows[0]["value"] if rows and rows[0]["value"] is not None else 0)
    return tools, out


def close(a, b) -> bool:
    return a is not None and abs(float(a) - float(b)) <= TOL * max(1.0, abs(float(b)))


def main() -> None:
    qs = yaml.safe_load((ROOT / "tests" / "eval_questions.yml").read_text(encoding="utf-8"))["questions"]
    raw = pd.read_csv(ROOT / "data" / "sim" / "ai_raw_answers.csv").set_index("question_id")
    ref = pd.read_csv(ROOT / "data" / "output" / "reference_values.csv").set_index("question_id")
    con = raw_connection()
    raw_vals = [con.sql(raw.loc[q["id"], "raw_sql"]).fetchone()[0] for q in qs]
    tools, mcp_vals = asyncio.run(mcp_answers([q["call"] for q in qs]))
    rows = []
    for q, rv, mv in zip(qs, raw_vals, mcp_vals):
        r = float(ref.loc[q["id"], "reference_value"])
        rows.append({"question_id": q["id"], "team": q["team"], "question": q["question"], "metric": q["call"]["metric"],
                     "reference_value": r, "raw_table_value": rv, "mcp_value": mv,
                     "raw_correct": close(rv, r), "mcp_correct": close(mv, r),
                     "raw_planted_trap": raw.loc[q["id"], "planted_trap"]})
    df = pd.DataFrame(rows)
    out = ROOT / "data" / "output" / "mcp_eval.csv"
    df.to_csv(out, index=False, encoding="utf-8")
    w = duckdb.connect(str(ROOT / "warehouse" / "learning.duckdb"))
    w.register("df", df)
    w.execute("create or replace table main.mcp_eval_results as select * from df")
    w.close()
    print(f"MCP tools: {tools}")
    print(f"raw-table accuracy {df.raw_correct.mean():.0%} ({df.raw_correct.sum()}/25) · MCP accuracy {df.mcp_correct.mean():.0%} "
          f"({df.mcp_correct.sum()}/25)")
    bad = df[df.raw_correct == (df.raw_planted_trap != "none")]
    if len(bad):
        print("note: trap / outcome mismatch on", list(bad.question_id))


if __name__ == "__main__":
    main()
