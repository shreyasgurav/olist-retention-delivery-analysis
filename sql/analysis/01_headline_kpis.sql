-- Question: How big is the business in this dataset, and how often do people buy again?
-- Scope: all valid orders (not canceled or unavailable), whole dataset.
-- Repeat customer = bought on 2 or more different days (see dim_customers).
with orders as (
    select * from marts.fct_orders where is_valid_order
),
people as (
    select * from marts.dim_customers
)
select
    (select count(*) from orders)                                   as valid_orders,
    (select count(*) from people)                                   as customers,
    (select round(sum(order_value), 0) from orders)                 as gmv_brl,
    (select round(avg(order_value), 2) from orders)                 as avg_order_value_brl,
    (select round(count(*) * 1.0 / count(distinct customer_unique_id), 3) from orders) as orders_per_customer,
    (select sum(is_repeat_customer::int) from people)               as repeat_customers,
    (select round(100.0 * avg(is_repeat_customer::int), 2) from people) as repeat_customer_pct,
    (select round(100.0 * sum(case when is_repeat_customer then total_value end) / sum(total_value), 2) from people)
                                                                    as repeat_customer_gmv_pct
