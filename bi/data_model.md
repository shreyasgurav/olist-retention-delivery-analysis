# Dashboard data model

Run `make bi` to create the CSV files in `bi/exports/`. Load all of them into Power BI (Get data > Text/CSV).

## Tables

| Table | Grain | Rows | Key |
|---|---|---|---|
| fct_orders | one row per order | 99,441 | order_id |
| fct_order_items | one row per item line | 112,650 | order_id + order_item_id |
| dim_customers | one row per person, with RFM segment | 94,990 | customer_unique_id |
| dim_sellers | one row per seller, with scorecard flag | 3,095 | seller_id |
| dim_products | one row per product | 32,951 | product_id |
| dim_date | one row per day, Sep 2016 to Oct 2018 | 791 | date_day |
| cohort_retention | one row per cohort and month offset | 210 | cohort + months_since_first |

## Relationships (all single direction, from dimension to fact)

| From (one side) | To (many side) |
|---|---|
| dim_date[date_day] | fct_orders[purchase_date] |
| dim_customers[customer_unique_id] | fct_orders[customer_unique_id] |
| dim_products[product_id] | fct_order_items[product_id] |
| dim_sellers[seller_id] | fct_order_items[seller_id] |
| fct_orders[order_id] | fct_order_items[order_id] |

Notes:
- Mark `dim_date` as the date table (Table tools > Mark as date table, column `date_day`).
- Customers with only canceled orders are not in `dim_customers`. Their orders are canceled, so they do not count in any valid-order measure.
- `cohort_retention` stays unrelated. It is already aggregated and feeds only the cohort heatmap.
- Set data types after loading: dates as Date, `*_at` columns as Date/Time, `is_*` columns as True/False.
