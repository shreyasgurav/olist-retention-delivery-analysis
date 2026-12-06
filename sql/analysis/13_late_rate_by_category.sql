-- Question: Which product categories are late most often?
-- Scope: item lines of delivered orders, categories with at least 500 delivered orders.
-- Lateness is an order-level fact, so an order with two categories counts in both.
select
    category,
    count(distinct order_id)                                     as delivered_orders,
    round(100.0 * count(distinct case when is_late then order_id end)
          / count(distinct order_id), 2)                         as late_pct,
    round(avg(freight_value), 2)                                 as avg_freight_brl,
    round(avg(seller_customer_km), 0)                            as avg_distance_km
from marts.fct_order_items
where is_delivered
group by 1
having count(distinct order_id) >= 500
order by late_pct desc, 1
