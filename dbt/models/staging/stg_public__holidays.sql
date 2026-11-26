-- PUBLIC DATA: UK public holidays (Nager.Date), England and UK-wide days.
select cast(holiday_date as date) as holiday_date, holiday_name
from {{ source('public', 'uk_public_holidays') }}
