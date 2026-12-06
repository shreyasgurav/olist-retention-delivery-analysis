# Interview notes

Questions an interviewer might ask about this project, with short honest answers. Every number is in `outputs/tables/`.

## About the problem

**1. What was the business question, in one line?**
Why do so few Olist customers buy again, and does late delivery hurt reviews and repeat buying? And what should operations and growth fix first?

**2. What was your main finding?**
Repeat buying is very rare (2.17% of customers bought on a second day), so growth is almost all new customers. The thing the business can act on is late delivery: late orders get a bad review 62.4% of the time against 9.3% on time, and lateness is concentrated in a few states and months.

**3. Did late delivery reduce repeat purchases?**
I could not show that. Repeat rate within 180 days was 1.61% after a late first order vs 2.03% after an on-time one, but p = 0.077, so the difference could be noise. I reported it as "not shown" instead of claiming it. Repeat buying is so rare that you need much more data to detect an effect of that size.

## About the data

**4. What was the trickiest data issue?**
`customer_id` is created per order, so every customer looks new. The real person is `customer_unique_id`. Using the wrong one makes the repeat rate exactly zero. I also found 848 people whose "repeat" orders were all on the same day, which is a split basket, not a return visit. So I defined a repeat customer as someone who bought on 2 or more different days.

**5. How did you handle duplicate reviews?**
547 orders had 2 or 3 reviews. I kept the one with the latest answer time per order, using `row_number()` over `partition by order_id order by review_answer_timestamp desc`.

**6. Why dbt? Why not just SQL scripts?**
dbt makes the cleaning steps visible and tested. Staging models clean one table each, marts build the star schema, and 46 tests (unique, not null, relationships, accepted values, and 3 custom ones) run on every build. If the data changes and breaks an assumption, the build fails instead of the analysis being quietly wrong.

**7. How did you make the results reproducible?**
Pinned package versions, a download script, and `make all` that rebuilds everything. I also found that DuckDB returned rows in a different order between runs, which changed the model results slightly. I fixed it with an explicit `order by` and tie-breakers on `arg_max`, then checked that two clean rebuilds gave identical output files.

## SQL concepts used

**8. Which SQL concepts did you use?**
- **CTEs** to build each query in readable steps.
- **Window functions:** `row_number()` to dedupe reviews, `sum(...) over ()` for percent of total, `count(*) over (partition by ...)`.
- **Joins:** fact to dimension joins, left joins for optional data (reviews, payments), and `exists` subqueries for "did this customer buy again within 180 days".
- **Cohort logic:** first purchase month per customer, `date_diff('month', ...)` for months since first order, and a cross join with a range of months to make the full cohort grid, including zeros.
- **`arg_max` / `arg_min`:** the category of the most expensive item, the first order of each customer.

**9. Walk me through the cohort query.**
Step 1: each customer's cohort is the month of their first valid order. Step 2: list every month each customer was active. Step 3: join them and compute months since the first order. Step 4: build a grid of every cohort and month offset, keep only cells we can fully observe (before Aug 2018), and left join the active counts so empty cells show 0. Retention = active customers / cohort size.

## Statistics and ML

**10. What test did you use and why?**
A two-proportion z-test, because I was comparing two rates (repeat rate or bad review rate) between two independent groups. I also ran chi-square on the same 2x2 table as a cross-check; chi-square equals z squared there, and a unit test checks that. I report the 95% confidence interval for the difference, not just the p-value.

**11. Explain the p-value of 0.077 in plain words.**
If late delivery really had no effect on repeat buying, we would see a gap this big or bigger about 7.7% of the time just by chance. That is not rare enough to rule out chance at the usual 5% level.

**12. Why PR-AUC and not accuracy?**
Only about 11% of test orders get a bad review. A model that says "no bad review" for everything would be 89% accurate and useless. PR-AUC measures how well the model ranks the rare bad cases at the top. I also report precision and recall for the top 10% of orders, which matches how a team with limited time would use it.

**13. Why a time-based split?**
In real use, the model is trained on past orders and used on future ones. A random split mixes future orders into training. I trained on orders before Apr 2018 and tested on Apr to Jul 2018.

**14. How did you avoid leakage?**
No review fields as features. Two versions of the model by prediction time: at dispatch (no delivery information) and at delivery. A unit test fails if delivery features enter the at-dispatch feature list. I left out seller history features because they need careful point-in-time calculation.

**15. Was the model good?**
Modest. At dispatch, PR-AUC was 0.23 against a base rate of 0.106, and the riskiest 10% of orders had 27% bad reviews. It beats the simple rule "seller missed the shipping deadline" (PR-AUC 0.12), so it adds something, but most flagged orders turn out fine. I would only use it for cheap actions, like a polite delivery update.

**16. What surprised you?**
The number of items was the second strongest feature. When I checked with SQL, orders from two or more sellers had 47.2% bad reviews even though only 1.0% were late, and half of their bad comments mentioned missing items. My hypothesis is that the order is marked delivered when the first parcel arrives. I would need shipment data to confirm it.

## Reflection

**17. What would you do differently or next?**
Get parcel-level data to test the partial delivery idea. Add seller history to the model. Design a proper A/B test for proactive contact, with a sample size calculation. And not spend time on retention modelling for this dataset, since there is too little repeat buying to model.

**18. What are the limits of your recommendations?**
The data is from 2016 to 2018 and anonymised. Everything is correlation. The 3,392 "excess bad reviews" number is an upper bound, because late orders also differ in region and season.
