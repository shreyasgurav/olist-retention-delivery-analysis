-- Question: Are customers whose first order arrived late less likely to buy again?
-- Scope: people whose first valid order was placed Jan 2017 to Feb 2018 and was delivered,
-- so everyone has at least 6 months of data after it (data ends Aug 2018).
-- Outcome: another valid order on a later day within 180 days of the first purchase.
-- The significance test for this table is in src/olist/stats.py (run by scripts/run_stats.py).
with base as (
    select
        c.customer_unique_id,
        c.first_order_late,
        cast(c.first_purchase_at as date) as first_date
    from marts.dim_customers c
    where c.first_purchase_at >= timestamp '2017-01-01'
      and c.first_purchase_at <  timestamp '2018-03-01'
      and c.first_order_delivered
),
outcome as (
    select
        b.*,
        exists (
            select 1 from marts.fct_orders o
            where o.customer_unique_id = b.customer_unique_id
              and o.is_valid_order
              and o.purchase_date >  b.first_date
              and o.purchase_date <= b.first_date + 180
        ) as repeat_180d
    from base b
)
select
    case when first_order_late then 'late' else 'on_time' end as first_order,
    count(*)                                  as customers,
    sum(repeat_180d::int)                     as repeat_customers,
    round(100.0 * avg(repeat_180d::int), 2)   as repeat_180d_pct
from outcome
group by 1
order by 1
