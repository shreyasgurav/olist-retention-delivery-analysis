-- Question: Which customer states get the most late deliveries?
-- Scope: delivered orders, states with at least 300 delivered orders (smaller states are too noisy).
select
    customer_state,
    count(*)                                     as delivered_orders,
    round(100.0 * avg(is_late::int), 2)          as late_pct,
    round(avg(delivery_days), 1)                 as avg_delivery_days,
    round(avg(promised_days), 1)                 as avg_promised_days,
    round(avg(review_score), 2)                  as avg_review
from marts.fct_orders
where is_delivered
group by 1
having count(*) >= 300
order by late_pct desc, 1
