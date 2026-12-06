-- Question: How does the review score change with how early or late the order arrived?
-- Scope: delivered orders that have a review. delay_days > 0 means late.
select
    case
        when delay_days <= -10 then '1. 10+ days early'
        when delay_days <= -1  then '2. 1-9 days early'
        when delay_days = 0    then '3. on the estimated day'
        when delay_days <= 3   then '4. 1-3 days late'
        when delay_days <= 7   then '5. 4-7 days late'
        when delay_days <= 14  then '6. 8-14 days late'
        else                        '7. 15+ days late'
    end                                          as delay_bucket,
    count(*)                                     as orders,
    round(avg(review_score), 2)                  as avg_review,
    round(100.0 * avg(is_bad_review::int), 1)    as bad_review_pct
from marts.fct_orders
where is_delivered and has_review
group by 1
order by 1
