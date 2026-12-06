-- Question: Of the people who first bought in a given month, what share bought again N months later?
-- Cohort = month of first valid order. Active in month N = has a valid order in that calendar month.
-- Only cells we can fully observe are kept (data ends Aug 2018), so recent cohorts have fewer months.
with cohorts as (
    select customer_unique_id, cohort_month
    from marts.dim_customers
    where cohort_month between date '2017-01-01' and date '2018-08-01'
),
sizes as (
    select cohort_month, count(*) as cohort_size from cohorts group by 1
),
activity as (
    select distinct customer_unique_id, purchase_month
    from marts.fct_orders
    where is_valid_order
),
active as (
    select
        c.cohort_month,
        date_diff('month', c.cohort_month, a.purchase_month) as months_since_first,
        count(distinct c.customer_unique_id)                 as active_customers
    from cohorts c
    join activity a using (customer_unique_id)
    where a.purchase_month >= c.cohort_month
    group by 1, 2
),
grid as (
    select s.cohort_month, s.cohort_size, m.months_since_first
    from sizes s
    cross join range(0, 20) m(months_since_first)
    where s.cohort_month + to_months(m.months_since_first) <= date '2018-08-01'
)
select
    strftime(g.cohort_month, '%Y-%m')               as cohort,
    g.months_since_first,
    g.cohort_size,
    coalesce(a.active_customers, 0)                 as active_customers,
    round(100.0 * coalesce(a.active_customers, 0) / g.cohort_size, 2) as retention_pct
from grid g
left join active a using (cohort_month, months_since_first)
order by g.cohort_month, g.months_since_first
