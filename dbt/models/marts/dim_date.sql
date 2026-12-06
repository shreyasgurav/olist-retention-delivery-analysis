-- One row per calendar day across the dataset's range. Used by the BI tool as a date table.
select
    cast(d as date)                       as date_day,
    year(d)                               as year,
    month(d)                              as month,
    cast(date_trunc('month', d) as date)  as month_start,
    strftime(d, '%Y-%m')                  as year_month,
    quarter(d)                            as quarter,
    isodow(d)                             as iso_day_of_week,
    isodow(d) in (6, 7)                   as is_weekend,
    d between cast('{{ var("analysis_start") }}' as date) and cast('{{ var("analysis_end") }}' as date) as in_analysis_window
from generate_series(timestamp '2016-09-01', timestamp '2018-10-31', interval 1 day) t(d)
