-- Every valid order must belong to a person in dim_customers.
select o.order_id
from {{ ref('fct_orders') }} o
left join {{ ref('dim_customers') }} c using (customer_unique_id)
where o.is_valid_order and c.customer_unique_id is null
