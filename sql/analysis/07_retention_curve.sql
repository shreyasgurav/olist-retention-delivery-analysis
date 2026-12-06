-- Question: Across all cohorts, what share of customers is active N months after their first order?
-- Weighted average: sum of active customers / sum of cohort sizes, using only cohorts observed at month N.
with cells as (
    with cohorts as (
        select customer_unique_id, cohort_month from marts.dim_customers
        where cohort_month between date '2017-01-01' and date '2018-08-01'
    ),
    sizes as (select cohort_month, count(*) as cohort_size from cohorts group by 1),
    activity as (select distinct customer_unique_id, purchase_month from marts.fct_orders where is_valid_order),
    active as (
        select c.cohort_month, date_diff('month', c.cohort_month, a.purchase_month) as m,
               count(distinct c.customer_unique_id) as n
        from cohorts c join activity a using (customer_unique_id)
        where a.purchase_month >= c.cohort_month
        group by 1, 2
    )
    select s.cohort_month, s.cohort_size, g.m, coalesce(a.n, 0) as n
    from sizes s
    cross join range(0, 20) g(m)
    left join active a on a.cohort_month = s.cohort_month and a.m = g.m
    where s.cohort_month + to_months(g.m) <= date '2018-08-01'
)
select
    m                                             as months_since_first,
    count(*)                                      as cohorts_observed,
    sum(cohort_size)                              as customers_observed,
    sum(n)                                        as active_customers,
    round(100.0 * sum(n) / sum(cohort_size), 3)   as retention_pct
from cells
group by 1
order by 1
