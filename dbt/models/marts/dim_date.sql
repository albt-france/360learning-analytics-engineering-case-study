-- Calendar 2012-12-31 to 2015-12-31 with ISO weeks and UK public holidays (PUBLIC DATA, Nager.Date).
with d as (
    select cast(range as date) as date_day
    from range(date '2012-12-31', date '2016-01-01', interval 1 day)
),
h as (
    select * from {{ ref('stg_public__holidays') }}
)
select
    d.date_day,
    cast(date_trunc('week', d.date_day) as date)                   as week_start,
    cast(date_trunc('month', d.date_day) as date)                  as month_start,
    year(d.date_day)                                               as year,
    isodow(d.date_day)                                             as iso_day_of_week,
    h.holiday_name is not null                                     as is_uk_public_holiday,
    h.holiday_name,
    max(h.holiday_name is not null) over (partition by date_trunc('week', d.date_day)) as is_holiday_week
from d
left join h on h.holiday_date = d.date_day
