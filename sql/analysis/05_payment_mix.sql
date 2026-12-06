-- Question: How do customers pay?
-- Uses payment lines, so an order paid with card plus voucher counts once for each type.
select
    p.payment_type,
    count(distinct p.order_id)                      as orders,
    round(sum(p.payment_value), 0)                  as amount_brl,
    round(100.0 * sum(p.payment_value) / sum(sum(p.payment_value)) over (), 2) as pct_of_amount,
    round(avg(p.payment_installments), 2)           as avg_installments
from staging.stg_order_payments p
join marts.fct_orders o using (order_id)
where o.is_valid_order
group by 1
order by amount_brl desc, payment_type
