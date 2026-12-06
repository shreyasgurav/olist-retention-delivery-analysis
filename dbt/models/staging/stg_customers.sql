-- One row per customer_id. Note: customer_id is created per order.
-- customer_unique_id is the real person, so use it for anything about customers.
select
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix   as zip_prefix,
    lower(customer_city)       as city,
    upper(customer_state)      as state
from {{ source('raw', 'customers') }}
