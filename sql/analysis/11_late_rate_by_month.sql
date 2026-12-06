-- Question: Did lateness change over time?
-- Scope: delivered orders, by purchase month, Jan 2017 to Aug 2018.
select
    strftime(purchase_month, '%Y-%m')            as month,
    count(*)                                     as delivered_orders,
    round(100.0 * avg(is_late::int), 2)          as late_pct,
    round(avg(delivery_days), 1)                 as avg_delivery_days,
    round(avg(review_score), 2)                  as avg_review
from marts.fct_orders
where is_delivered
  and purchase_date between date '2017-01-01' and date '2018-08-31'
group by 1
order by 1
