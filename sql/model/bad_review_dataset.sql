-- One row per delivered order with a review, for the bad review model.
-- Target: is_bad_review (score 1 or 2).
-- Every feature is known at or before delivery. Nothing from the review itself is used
-- (no comment text, no review dates), because that would leak the answer.
-- Window: purchases Jan 2017 to Jul 2018. August 2018 is left out because many August orders
-- were reviewed after the data ends, so the ones we see would be a biased sample.
with items as (
    select
        order_id,
        arg_max(category, (price, order_item_id))          as main_category,
        arg_max(seller_state, (price, order_item_id))      as seller_state,
        max(seller_customer_km)             as max_distance_km,
        max(shipping_limit_at)              as shipping_limit_at
    from marts.fct_order_items
    group by 1
),
product_info as (
    select
        i.order_id,
        arg_max(p.photos_qty, (i.price, i.order_item_id))         as photos_qty,
        arg_max(p.description_length, (i.price, i.order_item_id))  as description_length,
        sum(p.weight_g)                         as total_weight_g
    from staging.stg_order_items i
    join marts.dim_products p using (product_id)
    group by 1
)
select
    o.order_id,
    o.purchase_date,
    o.is_bad_review::int                               as target,

    -- known when the order is placed
    o.customer_state,
    i.seller_state,
    i.main_category,
    o.main_payment_type,
    o.installments,
    o.item_count,
    o.seller_count,
    o.items_value,
    o.freight_value,
    o.freight_value / nullif(o.order_value, 0)         as freight_share,
    o.promised_days,
    i.max_distance_km,
    p.photos_qty,
    p.description_length,
    p.total_weight_g,

    -- known when the seller hands the parcel to the carrier
    greatest(epoch(o.shipped_at - o.approved_at) / 86400.0, 0)       as seller_handling_days,
    (o.shipped_at > i.shipping_limit_at)::int                          as missed_shipping_limit,

    -- known only at delivery
    o.delivery_days,
    o.delay_days,
    o.is_late::int                                     as is_late
from marts.fct_orders o
join items i using (order_id)
left join product_info p using (order_id)
where o.is_delivered
  and o.has_review
  and o.purchase_date between date '2017-01-01' and date '2018-07-31'
order by o.order_id  -- fixed row order so the model gives the same result every run
