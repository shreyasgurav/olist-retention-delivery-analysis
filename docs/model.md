# Bad review model

## The question

Can we tell, before the customer writes a review, which orders are likely to get a bad one (1 or 2 stars)? If yes, the customer service team could contact those customers first.

This is a small, explainable model. The goal is to see whether it beats a simple rule, not to get the highest possible score.

## Data

- Source: `sql/model/bad_review_dataset.sql`, built on the dbt marts.
- Rows: delivered orders with a review, purchased Jan 2017 to Jul 2018. August 2018 is left out because many August orders were reviewed after the data ends, so the August orders we can see would be a biased sample.
- Target: `is_bad_review` (score 1 or 2). About 14.0% of training orders and 10.6% of test orders.

## Two versions, by when the prediction is made

| Version | When | Extra features it can use |
|---|---|---|
| At dispatch | when the seller hands the parcel to the carrier | order details plus seller handling time and whether the seller missed the shipping deadline |
| At delivery | when the parcel arrives | everything above plus actual delivery days and delay vs the estimate |

The at-dispatch version is the useful one for operations, because there is still time to act. The at-delivery version shows how much the actual delay adds.

Features known when the order is placed (both versions): customer state, seller state, main product category, payment type, installments, number of items, number of sellers, item value, freight value, freight share of the order, promised delivery days, seller to customer distance, product photos, description length, total weight.

## Method

- **Time-based split.** Train on orders before 1 Apr 2018 (63,566 orders), test on orders from 1 Apr to 31 Jul 2018 (25,664 orders). A random split would let the model learn from "future" orders, which it cannot do in real use.
- **Models.** Logistic regression (baseline, easy to explain) and histogram gradient boosting (a tree model that can capture non-linear effects, such as "a few days late is fine, a week late is not").
- **Class imbalance.** Both use `class_weight="balanced"`, so the rare bad reviews count more during training.
- **Simple rules to beat.** At dispatch: "flag if the seller missed the shipping deadline". At delivery: "flag if the order is late".
- **Metrics.** PR-AUC (area under the precision-recall curve), because accuracy is misleading when 89% of orders are fine. Also precision and recall if the team checks the riskiest 10% of orders, which matches how a team with limited time would use it.
- **Seeds and order.** Random seed 42 and a fixed row order, so every run gives the same numbers.

## Results (test set, Apr to Jul 2018)

From `outputs/tables/ml_metrics.csv`:

| Version | Model | PR-AUC | Precision, top 10% | Recall, top 10% |
|---|---|---|---|---|
| (random guess) | | 0.106 | 0.106 | 0.10 |
| At dispatch | rule: missed shipping limit | 0.117 | 0.167 | 0.158 |
| At dispatch | logistic regression | 0.217 | 0.266 | 0.251 |
| At dispatch | gradient boosting | 0.234 | 0.270 | 0.255 |
| At delivery | rule: is late | 0.189 | 0.265 | 0.250 |
| At delivery | logistic regression | 0.316 | 0.378 | 0.357 |
| At delivery | gradient boosting | 0.344 | 0.384 | 0.363 |

How to read this: if the team calls the riskiest 10% of orders at dispatch, about 27% of those customers would really leave a bad review. A random 10% would give about 11%. That list would contain about 25% of all bad reviews.

![PR curve](images/ml_pr_curve.png)

## What drives it

Permutation importance (`outputs/tables/ml_permutation_importance.csv`) shuffles one column at a time and measures how much PR-AUC drops.

- **At delivery:** delay in days is by far the strongest signal (PR-AUC drops by 0.149 without it), then number of items (0.066).
- **At dispatch:** seller handling time (0.051) and number of items (0.050) lead, then number of sellers (0.018).

![Importance](images/ml_importance_dispatch.png)

The number of items was a surprise, so I checked it with plain SQL (`sql/analysis/18_bad_review_by_basket.sql`). Orders from two or more sellers get a bad review 47.2% of the time, against 11.3% for one-item orders, even though only 1.0% of them are recorded as late. A rough keyword check of comments (`19_missing_item_complaints.sql`) shows that 51.0% of bad comments on multi-seller orders say something is missing or that only one item arrived, against 19.9% for one-item orders. My guess is that the order is marked delivered when the first parcel arrives. This is a hypothesis; Olist's shipment data would be needed to confirm it.

## Leakage checks

- No review fields are used (no comment text, no review dates).
- The at-dispatch version has a unit test (`tests/test_model_helpers.py`) that fails if delivery features slip in.
- 8.6% of reviews were written before the parcel arrived. For those orders, the at-delivery model uses information the customer did not have yet when reviewing. This is fine for the at-dispatch version, and it is one more reason to treat the at-delivery version as an upper bound.
- Seller history features (for example a seller's past late rate) would probably help, but they must be computed using only orders before each prediction date. I left them out to keep the first version simple and safe.

## Limits

- PR-AUC of 0.23 at dispatch is modest. The model ranks orders better than chance and better than a simple rule, but most flagged orders will not get a bad review.
- The bad review rate moved between train (14.0%) and test (10.6%), partly because Feb to Mar 2018 had many late deliveries. A model in production would need regular retraining.
- The score is a ranking, not a calibrated probability. The 0.5 threshold numbers in the CSV are shown for completeness, but the top 10% view is the one to use.
