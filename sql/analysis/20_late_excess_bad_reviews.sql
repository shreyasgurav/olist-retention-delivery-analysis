-- Question: Roughly how many bad reviews are linked to late delivery?
-- Method: if late orders had the same bad review rate as on-time orders, how many fewer bad reviews?
-- This is an UPPER BOUND and not proof of cause: late orders may differ in other ways too.
-- Scope: delivered orders with a review.
with rates as (
    select
        sum(case when is_late then 1 else 0 end)                       as late_orders,
        sum(case when is_late and is_bad_review then 1 else 0 end)     as late_bad,
        avg(case when not is_late then is_bad_review::int end)         as on_time_bad_rate,
        sum(is_bad_review::int)                                        as all_bad
    from marts.fct_orders
    where is_delivered and has_review
)
select
    late_orders,
    late_bad,
    round(100.0 * on_time_bad_rate, 2)                                 as on_time_bad_rate_pct,
    round(late_bad - late_orders * on_time_bad_rate, 0)                as excess_bad_reviews,
    all_bad                                                            as all_bad_reviews,
    round(100.0 * (late_bad - late_orders * on_time_bad_rate) / all_bad, 1) as excess_pct_of_all_bad
from rates
