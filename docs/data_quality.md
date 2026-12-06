# Data quality notes

These notes come from profiling the raw tables after `make warehouse`. Each issue says what I found and how the dbt models handle it. All counts are from the raw data as downloaded (Kaggle dataset `olistbr/brazilian-ecommerce`, version 2).

## Row counts

| Raw table | Rows | Grain |
|---|---|---|
| orders | 99,441 | one row per order |
| customers | 99,441 | one row per `customer_id` (see issue 1) |
| order_items | 112,650 | one row per item line in an order |
| order_payments | 103,886 | one row per payment line |
| order_reviews | 99,224 | should be one per order, but is not (see issue 3) |
| products | 32,951 | one row per product |
| sellers | 3,095 | one row per seller |
| geolocation | 1,000,163 | many points per zip prefix (19,015 prefixes) |
| category_translation | 71 | Portuguese to English category names |

## Issues and how they are handled

**1. `customer_id` is not a person.** Olist creates a new `customer_id` for every order. There are 99,441 `customer_id` values but only 96,096 `customer_unique_id` values. Using `customer_id` would make every customer look like a one-time buyer.
Handling: all customer analysis uses `customer_unique_id`. `dim_customers` is one row per `customer_unique_id`.

**2. Several orders on the same day.** 2,997 people have more than one order. For 848 of them, all orders are on the same day. That looks like one shopping trip split into several orders (for example, items from different sellers), not a customer coming back.
Handling: a "repeat customer" is someone who bought on 2 or more different days. Frequency in RFM is the number of distinct purchase days.

**3. Duplicate reviews.** 547 orders have 2 or 3 reviews, and `review_id` is not unique (98,410 distinct ids for 99,224 rows).
Handling: `stg_order_reviews` keeps one review per order, the one with the latest answer time, because it is the customer's most recent opinion.

**4. Incomplete months at both ends.** Orders run from Sep 2016 to Oct 2018, but Sep 2016 has 4 orders, Nov 2016 has none, Dec 2016 has 1, and Sep to Oct 2018 have 20 orders in total (none delivered).
Handling: time-based analysis uses Jan 2017 to Aug 2018 (set as `analysis_start` and `analysis_end` in `dbt_project.yml`). Totals like GMV use all valid orders.

**5. Canceled and unavailable orders.** 625 orders are `canceled` and 609 are `unavailable`. 775 orders have no items at all, mostly these two statuses.
Handling: a "valid order" is any order not in these two statuses. Revenue and customer metrics use valid orders only.

**6. Delivered status without a delivery date.** 8 orders are `delivered` but have no customer delivery date, and 6 `canceled` orders do have one.
Handling: `is_delivered` needs both status `delivered` and a delivery date. Delivery metrics use only these 96,470 orders.

**7. Carrier date before purchase.** 166 orders show the parcel handed to the carrier before the order was placed. This is likely a data entry or time zone problem.
Handling: kept as is. In the model, seller handling time is clipped at 0.

**8. Missing and untranslated categories.** 610 products have no category. Two categories (`pc_gamer` and `portateis_cozinha_e_preparadores_de_alimentos`) have no English name.
Handling: missing becomes `unknown`; the two names are translated by hand in `stg_products`.

**9. Reviews written before delivery.** 8,320 of 96,359 reviews on delivered orders (8.6%) were created before the parcel arrived. Olist sends the survey around the estimated delivery date, so a customer whose parcel is late can review it before it arrives.
Handling: kept, because these are real opinions. It matters for the model: see "Leakage" in `docs/model.md`.

**10. Geolocation noise.** The geolocation table has about 53 points per zip prefix on average, and a few points fall outside Brazil.
Handling: `stg_geolocation` drops points outside a rough Brazil box and averages the rest, giving one point per zip prefix.

**11. Payments vs order value.** Payments should equal item prices plus freight. Only 0.17% of valid orders differ by more than 5 BRL (vouchers and card interest explain small gaps).
Handling: a dbt test fails if this share goes above 2%.

**12. Other odd values (kept as is).** 383 item lines have zero freight. 9 payment lines have a value of 0. 2 payment lines have 0 installments. 3 payments have type `not_defined`. These are small and do not change any result.

## Tests

`dbt build` runs 46 data tests: unique and not null keys, relationships between facts and dimensions, accepted values for order status, payment type and review score, and 3 custom tests (`dbt/tests/`). All pass on the current data.
