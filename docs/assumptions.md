# Assumptions

Public learning-platform data used as a stand-in. No 360Learning data.

## Mapping OULAD to an LMS vendor's world (modelling assumption)
| OULAD | Read here as | Why it is reasonable, and its limit |
|---|---|---|
| Module (AAA to GGG) | **programme** | a set of content and assessments followed by many learners; but a university module is longer and more academic than most corporate programmes |
| Presentation (e.g. 2014J) | **cohort** of the programme | same content, fixed start and end; corporate cohorts are often shorter |
| Student | **learner** | one person, several enrolments possible (3,538 learners have more than one) |
| Content item (`vle`) and its type | **content** (resource, quiz, forum...) | same idea as LMS content types |
| Click rows (`studentVle`) | **learning events** | daily clicks only: no time spent, no completion event |
| Final result | **completion** (Pass or Distinction) | a corporate LMS usually records completion directly |

## Calendar (OULAD gives days relative to the presentation start)
- The OULAD documentation says presentation **B starts in February** and **J in October**. We use the **1st of the month**:
  cohort start = 1 February or 1 October of the presentation year; event date = start + day offset (-25 to 269).
- Weekly figures use ISO weeks (Monday). UK public holidays 2013-2015 (Nager.Date, England and UK-wide days) mark holiday weeks.
- The exact start day is unknown: weekly figures may be shifted by a few days.

## Simulated customer layer (`src/simulate_accounts.py`, seed 42)
- **60 accounts** `ACC01`..`ACC60`: 30 Core, 18 Pro, 12 Enterprise; generic sectors; contract start in January 2013
  (ACC17: 15 January 2014); renewal dates between November 2014 and June 2015.
- **Learner -> account**: each learner belongs to exactly one account. Learners whose first cohort is in 2013 are
  assigned 50% Core / 35% Pro / 15% Enterprise, those first seen in 2014 20% / 25% / 55% (the mix moves to Enterprise:
  event E4). Within a plan, accounts are drawn with a fixed size weight.
- **ACC17**: 120 learners whose only enrolment is BBB-2014B (event E8 / F1).
- **Seats** per account and year are fitted so that each plan's utilisation is close to a target that falls from
  2013 to 2014 (Core 45% -> 40%, Pro 60% -> 55%, Enterprise 85% -> 80%), with +/-8% noise. 2015 reuses 2014 seats.
- **ARR** = seats 2014 x a hypothetical list price (Core 60, Pro 95, Enterprise 140 EUR per seat per year).
- **Replay (E2)**: every click row of ACC23 in the week of 10 March 2014 is sent a second time with a new load id.
- **Legacy queries** (`dbt/models/legacy/`): three team tiles rebuilt with their historical defects.
- **Requests and raw-table answers**: written by hand, roles only, no language model.

## Definitions chosen (owners to confirm with the business)
- Completion denominator = started enrolments (not unregistered on or before day 0).
- Active = at least one click on or before the unregistration day.
- At risk on day 28 = bottom quarter of clicks up to day 28 within the cohort, among learners still enrolled on day 28.
- Account alert = active learners of the last 4 weeks <= 20% of the 4 weeks before (with at least 10 before), only
  while a cohort of the account is running.
