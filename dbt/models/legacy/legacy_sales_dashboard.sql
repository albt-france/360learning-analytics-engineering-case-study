-- LEGACY (SIMULATED history): the Sales team's "programme health" tile.
-- Defects: enrolments are counted AFTER joining assessment submissions, so each enrolment is counted once per
-- submission (fan-out, E3); completion = (Pass + Distinction) / learners who received a result, withdrawals ignored (E1).
with info as (
    select code_module, code_presentation, id_student, final_result from {{ source('oulad', 'studentInfo') }}
),
sub as (
    select s.id_student, a.code_module, a.code_presentation
    from {{ source('oulad', 'studentAssessment') }} s
    join {{ source('oulad', 'assessments') }} a using (id_assessment)
)
select
    (select count(*)
       from info i
       left join sub s using (code_module, code_presentation, id_student))      as enrolments,
    (select count(*) filter (where final_result in ('Pass', 'Distinction')) * 1.0
            / count(*) filter (where final_result <> 'Withdrawn') from info)    as completion_rate_sales
