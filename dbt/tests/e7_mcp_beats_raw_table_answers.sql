{{ config(tags=['post_eval']) }}
-- E7: on 25 business questions, answers through the MCP server (governed metrics only) all match the reference
-- values, while hand-written raw-table answers (SIMULATED) are wrong in at least 40% of cases.
-- Runs after tests/eval_mcp.py has loaded its results (dbt test --select tag:post_eval).
select 'MCP accuracy below 100% or raw-table accuracy not below 60%' as failure
from (
    select count(*) as n,
           avg(case when mcp_correct then 1.0 else 0 end) as mcp_acc,
           avg(case when raw_correct then 1.0 else 0 end) as raw_acc
    from {{ source('eval', 'mcp_eval_results') }}
)
where not (n = 25 and mcp_acc = 1 and raw_acc < 0.6)
