-- Question: For each customer, how recently, how often and how much did they buy?
-- Reference date is 2018-09-01, the day after the last full month of data.
-- Frequency = number of distinct purchase days. Monetary = total order value (BRL).
-- The scoring into segments is done in Python (src/olist/rfm.py) so the rule can be unit tested.
select
    customer_unique_id,
    date_diff('day', max(purchase_date), date '2018-09-01') as recency_days,
    count(distinct purchase_date)                          as frequency,
    round(sum(order_value), 2)                             as monetary_brl
from marts.fct_orders
where is_valid_order
  and purchase_date <= date '2018-08-31'
group by 1
