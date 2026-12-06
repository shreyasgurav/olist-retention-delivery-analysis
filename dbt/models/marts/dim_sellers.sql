-- One row per seller.
select
    s.seller_id,
    s.state,
    s.city,
    s.zip_prefix,
    min(i.shipping_limit_at) as first_shipping_limit_at,
    count(distinct i.order_id) as lifetime_orders
from {{ ref('stg_sellers') }} s
left join {{ ref('stg_order_items') }} i using (seller_id)
group by 1, 2, 3, 4
