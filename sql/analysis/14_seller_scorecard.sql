-- Question: Which sellers do well and which ones hurt the customer experience?
-- One row per seller with at least 30 delivered orders (fewer is too noisy to judge).
-- Flag rule (kept simple so anyone can check it):
--   at_risk = late rate >= 15% (more than double the overall 6.8%) or average review < 3.5
--   top     = late rate <= 5% and average review >= 4.3 and not at_risk
--   ok      = everyone else
-- Note: an order with two sellers gives its review and late flag to both sellers.
with seller_orders as (
    select
        seller_id,
        order_id,
        any_value(seller_state)       as seller_state,
        any_value(order_status)       as order_status,
        any_value(is_valid_order)     as is_valid_order,
        any_value(is_delivered)       as is_delivered,
        any_value(is_late)            as is_late,
        any_value(review_score)       as review_score,
        sum(price)                    as seller_revenue
    from marts.fct_order_items
    group by 1, 2
),
scored as (
    select
        seller_id,
        any_value(seller_state)                                        as seller_state,
        count(*)                                                       as orders,
        sum(is_delivered::int)                                         as delivered_orders,
        round(sum(case when is_valid_order then seller_revenue end), 2) as revenue_brl,
        round(100.0 * avg(case when is_delivered then is_late::int end), 2) as late_pct,
        round(avg(review_score), 2)                                    as avg_review,
        round(100.0 * avg((order_status in ('canceled', 'unavailable'))::int), 2) as cancel_pct
    from seller_orders
    group by 1
)
select
    *,
    case
        when late_pct >= 15 or avg_review < 3.5 then 'at_risk'
        when late_pct <= 5 and avg_review >= 4.3 then 'top'
        else 'ok'
    end as seller_flag
from scored
where delivered_orders >= 30
order by revenue_brl desc, seller_id
