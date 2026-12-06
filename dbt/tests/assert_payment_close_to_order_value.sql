-- Payments should roughly equal items + freight. Vouchers and interest on installments
-- cause small gaps, so we only fail if more than 2% of valid orders differ by over 5 BRL.
with diffs as (
    select abs(payment_value - order_value) > 5 as big_gap
    from {{ ref('fct_orders') }}
    where is_valid_order and payment_value is not null and item_count > 0
)
select avg(big_gap::int) as share_big_gap
from diffs
having avg(big_gap::int) > 0.02
