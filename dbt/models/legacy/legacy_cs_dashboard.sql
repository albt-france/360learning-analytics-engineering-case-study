-- LEGACY (SIMULATED history): the Customer Success team's completion tile.
-- Definition: Pass / enrolments not withdrawn. Distinction is NOT counted as completed (E1).
select
    count(*) filter (where final_result = 'Pass') * 1.0
        / count(*) filter (where final_result <> 'Withdrawn')   as completion_rate_cs
from {{ source('oulad', 'studentInfo') }}
