-- One row per item line, with order, product and seller context.
-- Use this for category and seller analysis, because one order can have several sellers.
with geo as (
    select * from {{ ref('stg_geolocation') }}
)

select
    i.order_id,
    i.order_item_id,
    i.product_id,
    i.seller_id,
    i.price,
    i.freight_value,
    i.shipping_limit_at,

    o.customer_unique_id,
    o.customer_state,
    o.order_status,
    o.is_valid_order,
    o.is_delivered,
    o.purchased_at,
    o.purchase_month,
    o.delay_days,
    o.is_late,
    o.review_score,
    o.is_bad_review,

    p.category,
    s.state as seller_state,

    -- Straight-line distance between seller and customer (haversine formula), in km.
    -- Null when either zip prefix has no coordinates.
    round(2 * 6371 * asin(sqrt(
        pow(sin(radians(cg.lat - sg.lat) / 2), 2)
        + cos(radians(sg.lat)) * cos(radians(cg.lat)) * pow(sin(radians(cg.lng - sg.lng) / 2), 2)
    )), 1) as seller_customer_km
from {{ ref('stg_order_items') }} i
join {{ ref('fct_orders') }} o        using (order_id)
left join {{ ref('stg_products') }} p using (product_id)
left join {{ ref('stg_sellers') }} s  using (seller_id)
left join geo sg on sg.zip_prefix = s.zip_prefix
left join geo cg on cg.zip_prefix = o.customer_zip_prefix
