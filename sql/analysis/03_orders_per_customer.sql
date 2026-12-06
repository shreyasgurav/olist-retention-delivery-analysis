-- Question: How many times does a typical person buy?
-- Counts distinct purchase days per person (several orders on one day count as one visit).
select
    purchase_days,
    count(*)                                          as customers,
    round(100.0 * count(*) / sum(count(*)) over (), 2) as pct_of_customers,
    round(sum(total_value), 0)                        as gmv_brl,
    round(100.0 * sum(total_value) / sum(sum(total_value)) over (), 2) as pct_of_gmv
from marts.dim_customers
group by 1
order by 1
