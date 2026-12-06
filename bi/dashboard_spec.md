# Dashboard spec (3 pages)

Audience: operations and growth leads. Each page answers one question. Keep the same filter bar on every page: date range (dim_date[date_day]), customer state, product category.

Use one main color for bars and lines, and a second color only to mark "late" or "at risk". No 3D, no pie charts with more than 3 slices.

## Page 1. Executive overview
Question: How big is the business and how is it trending?

| Visual | Type | Fields | Notes |
|---|---|---|---|
| KPI cards | Card x 5 | GMV, Valid Orders, AOV, Customers, Repeat Customer % | Top row |
| Monthly GMV and orders | Line chart (two small charts, not dual axis) | dim_date[year_month] vs GMV; same axis vs Valid Orders | Filter to in_analysis_window = True |
| Top categories by GMV | Bar chart, horizontal | dim_products[category] vs GMV | Top 10 |
| Payment mix | Bar chart | fct_orders[main_payment_type] vs Valid Orders | |

## Page 2. Customers and retention
Question: Do customers come back, and who are they?

| Visual | Type | Fields | Notes |
|---|---|---|---|
| Cohort heatmap | Matrix with conditional formatting | rows cohort_retention[cohort], columns months_since_first, value Cohort Retention % | Single-hue color scale. Month 0 is always 100%, so start the color scale at month 1 |
| Retention curve | Line chart | months_since_first vs Cohort Retention % | Exclude month 0 |
| RFM segments | Clustered bar | dim_customers[segment] vs % of customers and Segment Revenue Share | |
| New vs repeat customers | Stacked column | year_month vs New Customers and Customers minus New Customers | |

Text box on this page: "About 98% of customers buy only once. Retention numbers are small and noisy, so read them as direction only."

## Page 3. Delivery and sellers
Question: Where are deliveries late, and which sellers need attention?

| Visual | Type | Fields | Notes |
|---|---|---|---|
| KPI cards | Card x 4 | Late %, Avg Delivery Days, Avg Review, Bad Review % | |
| Late % by state | Filled map or bar chart | fct_orders[customer_state] vs Late % | Bar chart is easier to read; map is optional |
| Bad review % by delay bucket | Column chart | delay bucket (calculated column, same buckets as `10_review_by_delay_bucket.sql`) vs Bad Review % | Color late buckets differently |
| Late % by month | Line chart | year_month vs Late % | |
| Seller scorecard | Table | seller_id, state, Seller Revenue, late_pct, avg_review, seller_flag | Conditional format on seller_flag; slicer on seller_flag |

Delay bucket calculated column (in fct_orders):

```DAX
Delay Bucket =
SWITCH ( TRUE (),
    ISBLANK ( fct_orders[delay_days] ), BLANK (),
    fct_orders[delay_days] <= -10, "1. 10+ days early",
    fct_orders[delay_days] <= -1,  "2. 1-9 days early",
    fct_orders[delay_days] = 0,    "3. on the estimated day",
    fct_orders[delay_days] <= 3,   "4. 1-3 days late",
    fct_orders[delay_days] <= 7,   "5. 4-7 days late",
    fct_orders[delay_days] <= 14,  "6. 8-14 days late",
    "7. 15+ days late"
)
```

## As built

The first version of the dashboard follows this spec with a few differences:
- **Page 1:** category chart uses `Item GMV` (see `dax_measures.md`). Monthly orders chart was left out; GMV by month is enough.
- **Page 2:** the "new vs repeat customers" chart was left out, and the takeaway text sits in a text box. The retention curve is weighted across cohorts.
- **Page 3:** no `Avg Delivery Days` card (cards are Late %, Bad Review %, Avg Review, Delivered Orders). Late % by state is a bar chart of the 15 highest states. The seller table is filtered to the 49 `at_risk` sellers. The filter bar was not added to every page.
- Screenshots are in `docs/images/dashboard_page1.png` to `dashboard_page3.png`.

## Checks before taking screenshots
- With no filters, GMV should show 15,735,527 BRL and Valid Orders 98,207 (same as `outputs/tables/01_headline_kpis.csv`).
- Late % should show 6.77% (same as `09_delivery_overview.csv`).
- Save screenshots as `docs/images/dashboard_page1.png`, `dashboard_page2.png`, `dashboard_page3.png`.
