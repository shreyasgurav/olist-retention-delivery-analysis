-- One row per real person (customer_unique_id).
-- Purchase counts use valid orders only. A "repeat customer" bought on 2 or more different days,
-- because 848 people placed several orders on one day, which looks like a split basket, not a return visit.
with valid as (
    select * from {{ ref('fct_orders') }} where is_valid_order
),

first_order as (
    select
        customer_unique_id,
        arg_min(order_id, (purchased_at, order_id))       as first_order_id,
        arg_min(customer_state, (purchased_at, order_id)) as state
    from valid
    group by 1
),

agg as (
    select
        customer_unique_id,
        min(purchased_at)                   as first_purchase_at,
        max(purchased_at)                   as last_purchase_at,
        count(*)                            as valid_orders,
        count(distinct purchase_date)       as purchase_days,
        sum(order_value)                    as total_value
    from valid
    group by 1
)

select
    a.customer_unique_id,
    f.state,
    f.first_order_id,
    a.first_purchase_at,
    cast(date_trunc('month', a.first_purchase_at) as date) as cohort_month,
    a.last_purchase_at,
    a.valid_orders,
    a.purchase_days,
    a.purchase_days >= 2                   as is_repeat_customer,
    round(a.total_value, 2)                as total_value,
    fo.is_delivered                        as first_order_delivered,
    fo.is_late                             as first_order_late,
    fo.delay_days                          as first_order_delay_days,
    fo.review_score                        as first_order_review_score
from agg a
join first_order f using (customer_unique_id)
join {{ ref('fct_orders') }} fo on fo.order_id = f.first_order_id
