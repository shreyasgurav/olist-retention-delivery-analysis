-- Question: Which product categories bring the most revenue, and how do they review?
-- Scope: item lines of valid orders. Revenue here = item price + freight.
select
    category,
    count(distinct order_id)                       as orders,
    count(*)                                       as items,
    round(sum(price + freight_value), 0)           as gmv_brl,
    round(100.0 * sum(price + freight_value) / sum(sum(price + freight_value)) over (), 2) as pct_of_gmv,
    round(avg(price), 2)                           as avg_item_price_brl,
    round(avg(review_score), 2)                    as avg_review
from marts.fct_order_items
where is_valid_order
group by 1
order by gmv_brl desc, category
limit 15
