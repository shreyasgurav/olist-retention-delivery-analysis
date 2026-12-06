-- Question: Does the review score of the first order relate to buying again?
-- Same scope and outcome as 16_first_order_late_vs_repeat.sql.
with base as (
    select c.customer_unique_id, c.first_order_review_score, cast(c.first_purchase_at as date) as first_date
    from marts.dim_customers c
    where c.first_purchase_at >= timestamp '2017-01-01'
      and c.first_purchase_at <  timestamp '2018-03-01'
      and c.first_order_delivered
)
select
    coalesce(cast(first_order_review_score as varchar), 'no review') as first_order_review,
    count(*) as customers,
    round(100.0 * avg((exists (
        select 1 from marts.fct_orders o
        where o.customer_unique_id = b.customer_unique_id and o.is_valid_order
          and o.purchase_date > b.first_date and o.purchase_date <= b.first_date + 180
    ))::int), 2) as repeat_180d_pct
from base b
group by 1
order by 1
