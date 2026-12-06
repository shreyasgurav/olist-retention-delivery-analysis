-- Question: How did orders, GMV and average order value move month by month?
-- Scope: valid orders, Jan 2017 to Aug 2018 (the months with full data).
-- new_customers = people whose first valid order was in that month.
select
    strftime(o.purchase_month, '%Y-%m')                   as month,
    count(*)                                              as orders,
    count(distinct o.customer_unique_id)                  as active_customers,
    count(distinct case when c.cohort_month = o.purchase_month then o.customer_unique_id end) as new_customers,
    round(sum(o.order_value), 0)                          as gmv_brl,
    round(avg(o.order_value), 2)                          as avg_order_value_brl
from marts.fct_orders o
join marts.dim_customers c using (customer_unique_id)
where o.is_valid_order
  and o.purchase_date between date '2017-01-01' and date '2018-08-31'
group by 1
order by 1
