# Why do so few Olist customers come back, and does late delivery hurt?

An analysis of about 100K orders from Olist, a Brazilian online marketplace, to find out why customers rarely buy again, how late delivery affects reviews, and what the operations and growth teams should fix first.

**Stack:** DuckDB, dbt, SQL, Python (pandas, scikit-learn), Power BI

## Business context

Olist connects small sellers to large Brazilian marketplaces. It grows by bringing in new customers. This project is written for an **operations lead** and a **growth lead** who want to know two things:

1. Do customers come back, and can a retention plan work?
2. Is late delivery hurting the customer experience, and where should we fix it first?

The one-page answer is in [docs/memo.md](docs/memo.md).

## Key findings

**1. Almost nobody comes back.** Only 2.17% of the 94,990 customers bought on more than one day, and they bring only 4.21% of GMV. Of all customers, 0.48% buy again in the month after their first order, and after that it stays below 0.35% a month. Growth here comes almost entirely from new customers.

![Retention curve](docs/images/retention_curve.png)

**2. Late delivery is the clearest driver of bad reviews.** 6.77% of delivered orders arrive after the estimated date. Late orders get a 1 or 2 star review 62.4% of the time, against 9.3% for orders that arrive on time (two-proportion z-test, p < 0.001). The bad review rate jumps once an order is 4 or more days late.

![Bad review rate by delay](docs/images/review_by_delay.png)

**3. Lateness depends on where the customer lives, not on what they bought.** Late rates go from 4.0% in Paraná and 4.5% in São Paulo up to 21.4% in Alagoas and 17.4% in Maranhão. Across product categories the range is only 4.3% to 8.1%. Lateness also spiked for orders placed in Nov 2017 (12.4%) and Feb to Mar 2018 (14.1% and 19.0%).

![Late rate by state](docs/images/late_by_state.png)

**4. Orders split across several sellers get bad reviews even when they are on time.** These orders get a bad review 47.2% of the time, though only 1.0% are recorded as late. In 51.0% of their bad comments, customers say an item is missing or only one item arrived. For one-item orders the bad review rate is 11.3%.

![Bad review by basket type](docs/images/bad_review_by_basket.png)

**5. A simple model can flag risky orders before delivery, but only modestly.** If the team checks the 10% of orders the model ranks riskiest when the parcel ships, 27% of them really get a bad review, against 10.6% at random. That list holds 25% of all bad reviews. The strongest early signs are slow seller handling and the number of items in the order. Details: [docs/model.md](docs/model.md).

**What the data could not show.** Customers whose first order was late came back a little less often within 180 days (1.61% vs 2.03%). The difference is not statistically significant (p = 0.077, 95% confidence interval for the gap: -0.85 to 0.00 percentage points), so I do not claim that late delivery reduces repeat buying.

## Recommendations

1. **Fix delivery in the worst states and before peak months.** Start with AL, MA, SE, PI, CE, BA and RJ, and with the 49 sellers flagged "at risk" in the seller scorecard (late rate 14.6%). Expected effect: if late orders reviewed like on-time ones, there would be up to 3,392 fewer bad reviews (27.6% of all). This is an upper bound, not a forecast.
2. **Make multi-seller orders clear.** Tell customers at checkout that the order will come in several parcels, and mark an order delivered only when all parcels arrive. First check the "partial delivery" explanation with shipment data, because here it is a hypothesis.
3. **Test proactive contact for risky orders.** Use the at-dispatch model to pick the riskiest 10% of orders, message half of them about their delivery, and compare bad review rates with the other half.
4. **Do not plan growth around retention yet.** With repeat buying near 2%, first run a small test (for example a second-order offer to "New high spenders", 15.6% of customers and 28.5% of revenue) to learn whether repeat buying can be moved at all.

## Data

- **Source:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle, licence CC BY-NC-SA 4.0.
- **Size:** 99,441 orders, 112,650 item lines, 96,096 real customers, 3,095 sellers, 9 CSV tables.
- **Time range:** Sep 2016 to Oct 2018. Trends use Jan 2017 to Aug 2018, because the months at both ends are almost empty.
- **Download:** `scripts/download_data.py` (no Kaggle token needed for this public dataset). Raw files are not committed.
- **Known issues:** `customer_id` changes with every order, so customers are counted by `customer_unique_id`. 547 orders have duplicate reviews. Some orders are split into several orders on the same day. Full list: [docs/data_quality.md](docs/data_quality.md).

## Method

1. **Load.** Raw CSVs go into DuckDB as text, with no changes ([scripts/load_raw.py](scripts/load_raw.py)).
2. **Model with dbt.** Staging models clean and cast the data. Mart models form a star schema: `fct_orders`, `fct_order_items`, `dim_customers`, `dim_sellers`, `dim_products`, `dim_date`. 46 dbt tests check keys, relationships and allowed values ([dbt/models/](dbt/models/)).
3. **Analyse with SQL.** 20 numbered queries, each answering one question written in its header ([sql/analysis/](sql/analysis/)). Results go to [outputs/tables/](outputs/tables/).
4. **Cohorts.** Customers are grouped by the month of their first valid order. Retention in month N is the share active in that calendar month. Only months we can fully observe are counted.
5. **RFM segments.** Recency and monetary value are scored 1 to 5 by quintile. Frequency cannot be split into quintiles because 98% of customers bought once, so it is a simple count (1, 2, 3+). Repeat buyers form their own segments ([src/olist/rfm.py](src/olist/rfm.py)).

   ![RFM segments](docs/images/rfm_segments.png)

6. **Seller scorecard.** Sellers with at least 30 delivered orders are flagged `at_risk` if their late rate is 15% or more or their average review is below 3.5, and `top` if their late rate is 5% or less and their average review is 4.3 or more ([14_seller_scorecard.sql](sql/analysis/14_seller_scorecard.sql)).
7. **Statistics.** Two-proportion z-tests with confidence intervals, checked with chi-square ([src/olist/stats.py](src/olist/stats.py)).
8. **Model.** Logistic regression and gradient boosting predict a bad review, with a time-based train/test split, class weights for the imbalance, PR-AUC as the main metric, and permutation importance to explain it. Compared against simple rules ([docs/model.md](docs/model.md)).

A definition used everywhere: **valid order** = not canceled or unavailable. **GMV** = item prices plus freight. **Late** = delivered on a later day than the estimated date. **Bad review** = 1 or 2 stars.

## How to reproduce

Needs Python 3.12 and [uv](https://docs.astral.sh/uv/) (or plain `pip`). Takes about one minute after the download.

```bash
git clone https://github.com/shreyasgurav/olist-retention-delivery-analysis.git
cd olist-retention-delivery-analysis
make setup      # creates .venv and installs pinned packages
make all        # download data, build warehouse, run dbt + tests, analysis, model, charts, BI exports, pytest
```

Without `make`:

```bash
uv venv -p 3.12 .venv && uv pip install -p .venv -r requirements.txt
.venv/bin/python scripts/download_data.py
.venv/bin/python scripts/load_raw.py
cd dbt && ../.venv/bin/dbt build --profiles-dir . && cd ..
.venv/bin/python scripts/run_analysis.py
.venv/bin/python scripts/run_rfm.py
.venv/bin/python scripts/run_stats.py
.venv/bin/python scripts/train_model.py
.venv/bin/python scripts/make_charts.py
.venv/bin/python scripts/export_bi.py
.venv/bin/pytest -q
```

To browse the dbt documentation and lineage graph: `make docs`.

## Dashboard and memo

- **Memo:** [docs/memo.md](docs/memo.md), one page for decision makers.
- **Dashboard:** three pages built in Power BI (service, web). The data model, DAX measures and page layout are in [bi/](bi/). The Power BI file is not committed because I built it in the browser, so the screenshots below are the record of it. The data behind it is rebuilt by `scripts/export_bi.py`.

**Page 1. Overview:** GMV, orders, AOV, customers, repeat rate, monthly GMV, top categories, payment mix.

![Dashboard page 1](docs/images/dashboard_page1.png)

**Page 2. Customers and retention:** cohort heatmap, average retention curve, customer and revenue share by RFM segment.

![Dashboard page 2](docs/images/dashboard_page2.png)

**Page 3. Delivery and sellers:** late rate by state and month, bad review rate by delay, and the 49 at-risk sellers.

![Dashboard page 3](docs/images/dashboard_page3.png)

## Project layout

```
scripts/            download, load, and one script per pipeline step
dbt/models/         staging (clean) and marts (star schema), with tests
sql/analysis/       20 numbered analysis queries, one question each
sql/model/          dataset for the bad review model
src/olist/          Python modules: RFM, stats, model, charts
tests/              pytest tests for RFM, stats and model helpers
outputs/tables/     results of every query and script (CSV)
docs/               memo, data quality notes, model notes, charts
bi/                 dashboard data model, DAX measures, page spec
```

## Limitations

- **Old data.** The data covers 2016 to 2018. Delivery networks and customer habits have changed since then.
- **Anonymised and partial.** Olist removed names and some details, and the dataset may not include every order it handled. Reviews are only from customers who answered the survey.
- **Repeat buying is too rare to study well.** With about 2% repeat customers, small differences between groups cannot be told apart from noise.
- **Correlation, not cause.** Late orders differ from on-time orders in other ways (region, season, seller). The "excess bad reviews" number is an upper bound.
- **The multi-seller finding is a hypothesis.** The keyword check on comments is rough, and I do not have parcel-level shipment data to confirm it.
- **The model is modest.** PR-AUC of 0.23 at dispatch beats chance and simple rules, but most flagged orders will turn out fine.

## What I would do next

- Get parcel-level shipment data to test the partial delivery explanation.
- Add seller history features to the model, computed only from past orders.
- Design the A/B test for proactive contact: sample size, primary metric (bad review rate) and guardrails.
- Repeat the analysis on recent data if it becomes available.

## Tech stack

DuckDB 2.0, dbt-core 1.10 with dbt-duckdb, SQL (CTEs, window functions, cohort logic), Python 3.12, pandas, scikit-learn, SciPy, matplotlib, pytest, Power BI. Exact versions are in [requirements.txt](requirements.txt).
