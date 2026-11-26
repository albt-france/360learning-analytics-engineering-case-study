{% docs learner_key %}
Hashed learner identifier (16 hex characters). Built in staging from the pseudonymised OULAD id; the source id never
leaves the staging layer.
{% enddocs %}

{% docs cohort_code %}
Programme and cohort, e.g. `BBB-2014B`. Modelling assumption: an OULAD module is a programme and a presentation is a
cohort of that programme (docs/assumptions.md).
{% enddocs %}

{% docs counts_as_active %}
True when the click happened on or before the learner's unregistration day (or the learner never unregistered).
Clicks after unregistration are kept for audit but never count towards active learners.
{% enddocs %}

{% docs completion_definition %}
**Completion rate (governed)** = enrolments with final result Pass or Distinction / started enrolments.
Started = not unregistered on or before day 0. The two other historical definitions were renamed
`pass_rate_among_assessed` (former Sales tile) and `pass_rate_excluding_distinction` (former Customer Success tile).
{% enddocs %}

{% docs at_risk_definition %}
**At risk on day 28** = still enrolled on day 28 and clicks up to day 28 in the bottom quarter of the cohort.
Only information available on day 28 is used (no leakage, event E5).
{% enddocs %}

{% docs account_alert_definition %}
**Account at risk** = active learners of the last 4 weeks are 20% or less of the 4 weeks before (with at least 10
before) **and** at least one cohort of the account is still running. A drop after the planned end of a programme
is not a churn signal (false alarm F1, account ACC17).
{% enddocs %}
