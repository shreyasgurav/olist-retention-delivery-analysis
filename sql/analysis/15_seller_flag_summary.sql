-- Question: How much of the business sits with top, ok and at-risk sellers?
-- Uses the same per-seller logic and flag rule as 14_seller_scorecard.sql.
with seller_orders as (
    select
        seller_id, order_id,
        any_value(order_status)   as order_status,
        any_value(is_valid_order) as is_valid_order,
        any_value(is_delivered)   as is_delivered,
        any_value(is_late)        as is_late,
        any_value(review_score)   as review_score,
        sum(price)                as seller_revenue
    from marts.fct_order_items
    group by 1, 2
),
scored as (
    select
        seller_id,
        count(*)                                                as orders,
        sum(is_delivered::int)                                  as delivered_orders,
        sum(case when is_delivered and is_late then 1 else 0 end) as late_orders,
        sum(case when is_valid_order then seller_revenue end)   as revenue_brl,
        100.0 * avg(case when is_delivered then is_late::int end) as late_pct,
        avg(review_score)                                       as avg_review
    from seller_orders
    group by 1
),
flagged as (
    select *,
        case
            when late_pct >= 15 or avg_review < 3.5 then 'at_risk'
            when late_pct <= 5 and avg_review >= 4.3 then 'top'
            else 'ok'
        end as seller_flag
    from scored
    where delivered_orders >= 30
)
select
    seller_flag,
    count(*)                                                           as sellers,
    sum(orders)                                                        as orders,
    round(sum(revenue_brl), 0)                                         as revenue_brl,
    round(100.0 * sum(revenue_brl) / sum(sum(revenue_brl)) over (), 2) as pct_of_scorecard_revenue,
    round(100.0 * sum(late_orders) / sum(delivered_orders), 2)         as late_pct
from flagged
group by 1
order by 1
