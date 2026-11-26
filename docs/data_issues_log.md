# Data issues log

Every issue found while modelling, with its handling. Same columns as a team issues log: id, check, table, dimension,
severity, what was found (count), decision, status, source label. Counts measured on the full data on 26/11/2026.

| ID | Check | Table | Dimension | Severity | What was found | Decision | Status | Source |
|---|---|---|---|---|---|---|---|---|
| I01 | try_cast on read | studentAssessment | completeness | low | 173 of 173,912 scores coded `?` | read as text, `?` -> NULL; scores are not used in any metric | accepted | PUBLIC DATA |
| I02 | try_cast on read | assessments | completeness | low | 11 of 206 assessments without a due day (final exams) | kept, `due_day` NULL; `days_late` NULL for them | accepted | PUBLIC DATA |
| I03 | try_cast on read | studentRegistration | completeness | low | 45 enrolments without a registration day | kept; registration day not used in metrics | accepted | PUBLIC DATA |
| I04 | grain check | studentVle | uniqueness | high | the file is not unique on (learner, content, day): 1,614,505 keys appear on several rows | aggregate to learner x cohort x day x content type before setting a key (`int_learner_daily_activity`) | fixed in model | PUBLIC DATA |
| I05 | consistency | studentInfo x studentRegistration | consistency | medium | 93 Withdrawn enrolments have no unregistration day; 9 non-withdrawn enrolments (Fail) have one | status rule documented in `int_enrolment_status`; the 93 count as started and not completed | accepted, documented | PUBLIC DATA |
| I06 | business rule | studentRegistration | validity | medium | 3,097 enrolments unregistered on or before day 0 | excluded from "started" (denominator of completion and withdrawal) | fixed in model | PUBLIC DATA |
| I07 | business rule | studentVle | validity | medium | 15,427 activity rows (1,229 learners) after the learner's unregistration day | kept for audit, `counts_as_active = false`; never counted as active | fixed in model | PUBLIC DATA |
| I08 | completeness | vle | completeness | low | 5,243 of 6,364 content items without planned weeks | not used | accepted | PUBLIC DATA |
| I09 | re-load check (E2) | studentVle + replay | uniqueness | high | a pipeline replay re-sent 2,375 rows for one account and one week (ACC23, week of 10 March 2014) | staging keeps the earliest load per (learner, cohort, content, day); singular test `e2_` | fixed in staging | SIMULATED |
| I10 | grain check (E3) | legacy Sales query | uniqueness | high | enrolments counted after a join to submissions: 180,662 instead of 32,593 | `fct_enrolments` at enrolment grain; test `e3_` | legacy retired | SIMULATED |
| I11 | definition check (E1) | 3 legacy tiles | consistency | high | "completion rate" = 47.2%, 55.1% or 68.6% depending on the team | one governed `completion_rate`; other formulas renamed; test `e1_` | fixed in semantic layer | SIMULATED |
| I12 | dates | courses | validity | medium | OULAD gives days relative to the start, no calendar date | calendar built by assumption (B = 1 Feb, J = 1 Oct), docs/assumptions.md | accepted, documented | PUBLIC DATA |
| I13 | tooling | MetricFlow CLI | tooling | low | `mf query` computes the result but crashes when printing it on Windows (dbt-metricflow 0.16.0) | same engine called through its Python API (`src/mf_reference.py`) | worked around | n/a |
| I14 | banked results | studentAssessment | validity | low | 1,909 submissions carried over from a previous attempt (`is_banked`) | kept and flagged; they count as submissions | accepted | PUBLIC DATA |
