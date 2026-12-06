# DAX measures

Create a blank table called `_Measures` and add these. Each measure has a one-line meaning. The definitions match the SQL in `sql/analysis/`, so the dashboard and the README show the same numbers.

## Sales

```DAX
Valid Orders = CALCULATE ( COUNTROWS ( fct_orders ), fct_orders[is_valid_order] = TRUE () )
```
Orders that were not canceled or unavailable.

```DAX
GMV = CALCULATE ( SUM ( fct_orders[order_value] ), fct_orders[is_valid_order] = TRUE () )
```
Gross merchandise value: item prices plus freight for valid orders, in BRL.

```DAX
AOV = DIVIDE ( [GMV], [Valid Orders] )
```
Average order value.

```DAX
Customers = CALCULATE ( DISTINCTCOUNT ( fct_orders[customer_unique_id] ), fct_orders[is_valid_order] = TRUE () )
```
Distinct people with at least one valid order in the current filter.

```DAX
Orders per Customer = DIVIDE ( [Valid Orders], [Customers] )
```

```DAX
GMV MoM % =
VAR Prev = CALCULATE ( [GMV], DATEADD ( dim_date[date_day], -1, MONTH ) )
RETURN DIVIDE ( [GMV] - Prev, Prev )
```
Change in GMV against the previous month.

## Customers and retention

```DAX
Repeat Customer % = DIVIDE ( CALCULATE ( COUNTROWS ( dim_customers ), dim_customers[is_repeat_customer] = TRUE () ), COUNTROWS ( dim_customers ) )
```
Share of people who bought on 2 or more different days.

```DAX
New Customers =
CALCULATE (
    DISTINCTCOUNT ( fct_orders[customer_unique_id] ),
    fct_orders[is_valid_order] = TRUE (),
    FILTER ( fct_orders, fct_orders[purchase_month] = RELATED ( dim_customers[cohort_month] ) )
)
```
People whose first valid order was in the selected period (works at month level).

```DAX
Cohort Retention % = DIVIDE ( SUM ( cohort_retention[active_customers] ), SUM ( cohort_retention[cohort_size] ) )
```
For the cohort heatmap. Weighted across cohorts, like `07_retention_curve.sql`.

```DAX
Segment Revenue Share = DIVIDE ( SUM ( dim_customers[total_value] ), CALCULATE ( SUM ( dim_customers[total_value] ), ALL ( dim_customers[segment] ) ) )
```
Share of customer revenue held by each RFM segment.

## Delivery and reviews

```DAX
Delivered Orders = CALCULATE ( COUNTROWS ( fct_orders ), fct_orders[is_delivered] = TRUE () )
```

```DAX
Late % = DIVIDE ( CALCULATE ( COUNTROWS ( fct_orders ), fct_orders[is_late] = TRUE () ), [Delivered Orders] )
```
Share of delivered orders that arrived after the estimated date.

```DAX
Avg Delivery Days = CALCULATE ( AVERAGE ( fct_orders[delivery_days] ), fct_orders[is_delivered] = TRUE () )
```

```DAX
Avg Review = AVERAGE ( fct_orders[review_score] )
```

```DAX
Bad Review % = DIVIDE ( CALCULATE ( COUNTROWS ( fct_orders ), fct_orders[is_bad_review] = TRUE () ), CALCULATE ( COUNTROWS ( fct_orders ), fct_orders[has_review] = TRUE () ) )
```
Share of reviewed orders with 1 or 2 stars.

## Sellers

```DAX
Seller Revenue = CALCULATE ( SUM ( fct_order_items[price] ), fct_order_items[is_valid_order] = TRUE () )
```
Item revenue for valid orders (no freight). Use with seller visuals.

```DAX
At-Risk Sellers = CALCULATE ( COUNTROWS ( dim_sellers ), dim_sellers[seller_flag] = "at_risk" )
```
Sellers with late rate of 15% or more, or average review below 3.5 (30+ delivered orders).
