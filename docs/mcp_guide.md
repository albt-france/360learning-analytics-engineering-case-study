# MCP server guide

## What it is for
Teams want to ask questions in plain language, including through an AI assistant. The risk is a confident wrong
number. The server in `mcp_server/server.py` lets any MCP-compatible client read **governed metrics only**: the same
definitions as MetricFlow, the BI explores and `docs/metric_dictionary.md`.

## Tools
| Tool | Input | Returns |
|---|---|---|
| `list_metrics` | none | every governed metric with its one-sentence definition |
| `describe_metric` | `metric` | definition, owner, grain, allowed dimensions, time dimension, source table |
| `query_metric` | `metric`, `group_by` (list), `time_grain` (day/week/month/quarter/year), `filters` ({dimension: value or [values]}), `start`, `end` | rows, the definition, the SQL that was run |
| `list_datasets` | none | recommended sources of truth (table, grain, use, teams) |

## Guardrails
- No raw tables, no free SQL: `query_metric` only accepts a metric of the catalogue and its declared dimensions.
- Values are bound as parameters, never pasted into SQL.
- The warehouse is opened **read-only**; results are capped at 500 rows.
- Every call is logged to `logs/mcp_queries.jsonl` (tool, arguments, rows, error, duration). `logs/` is not in Git.

## Connect a client (example, paths relative to the repository)
```json
{
  "mcpServers": {
    "learning-metrics": {
      "command": "python",
      "args": ["mcp_server/server.py"],
      "cwd": "."
    }
  }
}
```
Build the warehouse first (`python run_all.py`). With Snowflake, the same tools would run against the governed views,
with a read-only role.

## How it was tested (no language model called)
`tests/eval_mcp.py` asks 25 business questions. For each one, the mapping question -> tool call is written by hand in
`tests/eval_questions.yml`; the harness starts the server and calls `query_metric` over the real MCP protocol (stdio).
The answers are compared with MetricFlow reference values (`data/output/reference_values.csv`), and so are
hand-written SIMULATED raw-table answers (`data/sim/ai_raw_answers.csv`): **25/25** right through the server,
**8/25** from raw tables.

## Limits
- A real assistant can still choose the wrong metric or the wrong filter. This is why each description says what is
  included and excluded, and why `describe_metric` should be called before `query_metric`.
- New questions need new metrics: the catalogue grows through pull requests, with an owner.
