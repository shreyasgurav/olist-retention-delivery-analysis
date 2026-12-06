-- Question: How fast are deliveries, how often are they late, and how good is the estimate?
-- Scope: delivered orders.
select
    count(*)                                         as delivered_orders,
    sum(is_late::int)                                as late_orders,
    round(100.0 * avg(is_late::int), 2)              as late_pct,
    round(avg(delivery_days), 1)                     as avg_delivery_days,
    round(median(delivery_days), 1)                  as median_delivery_days,
    round(avg(promised_days), 1)                     as avg_promised_days,
    round(median(delay_days), 0)                     as median_delay_days,
    round(avg(case when is_late then delay_days end), 1) as avg_days_late_when_late
from marts.fct_orders
where is_delivered
