-- One row per order, with totals, delivery timing and the review.
-- Definitions used everywhere in this project:
--   valid order   = status is not 'canceled' or 'unavailable'
--   order value   = item prices + freight (this is GMV, gross merchandise value)
--   delay_days    = delivered date minus estimated date, in days. Positive means late.
--   is_late       = delivered on a later calendar day than the estimated date
--   bad review    = review score of 1 or 2
with items as (
    select
        order_id,
        count(*)                   as item_count,
        count(distinct seller_id)  as seller_count,
        sum(price)                 as items_value,
        sum(freight_value)         as freight_value
    from {{ ref('stg_order_items') }}
    group by 1
),

payments as (
    select
        order_id,
        sum(payment_value)                    as payment_value,
        max(payment_installments)             as installments,
        arg_max(payment_type, (payment_value, payment_type)) as main_payment_type,
        count(*)                              as payment_lines
    from {{ ref('stg_order_payments') }}
    group by 1
),

orders as (
    select
        o.*,
        c.customer_unique_id,
        c.state       as customer_state,
        c.city        as customer_city,
        c.zip_prefix  as customer_zip_prefix,
        o.order_status = 'delivered' and o.delivered_at is not null as is_delivered
    from {{ ref('stg_orders') }} o
    join {{ ref('stg_customers') }} c using (customer_id)
)

select
    o.order_id,
    o.customer_id,
    o.customer_unique_id,
    o.customer_state,
    o.customer_city,
    o.customer_zip_prefix,
    o.order_status,
    o.order_status not in ('canceled', 'unavailable')        as is_valid_order,
    o.is_delivered,

    o.purchased_at,
    cast(o.purchased_at as date)                             as purchase_date,
    cast(date_trunc('month', o.purchased_at) as date)        as purchase_month,
    o.approved_at,
    o.shipped_at,
    o.delivered_at,
    o.estimated_delivery_at,

    coalesce(i.item_count, 0)                                as item_count,
    i.seller_count,
    i.items_value,
    i.freight_value,
    coalesce(i.items_value, 0) + coalesce(i.freight_value, 0) as order_value,
    p.payment_value,
    p.installments,
    p.main_payment_type,

    -- Delivery fields are only filled for delivered orders
    date_diff('day', cast(o.purchased_at as date), cast(o.estimated_delivery_at as date)) as promised_days,
    case when o.is_delivered
         then round(epoch(o.delivered_at - o.purchased_at) / 86400.0, 2) end              as delivery_days,
    case when o.is_delivered
         then date_diff('day', cast(o.estimated_delivery_at as date), cast(o.delivered_at as date)) end as delay_days,
    case when o.is_delivered
         then cast(o.delivered_at as date) > cast(o.estimated_delivery_at as date) end    as is_late,

    r.review_score,
    r.review_score is not null                               as has_review,
    r.review_score <= 2                                      as is_bad_review,
    r.has_comment                                            as review_has_comment,
    r.review_created_at,
    case when o.is_delivered then r.review_created_at < o.delivered_at end as review_before_delivery
from orders o
left join items i     using (order_id)
left join payments p  using (order_id)
left join {{ ref('stg_order_reviews') }} r using (order_id)
