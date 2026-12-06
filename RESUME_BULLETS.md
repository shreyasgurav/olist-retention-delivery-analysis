# Resume bullets

Pick 2 or 3. Every number is in `outputs/tables/`.

**Project line:** Olist E-commerce Retention and Delivery Analysis | SQL, dbt, DuckDB, Python, Power BI | github.com/shreyasgurav/olist-retention-delivery-analysis

1. Built a DuckDB and dbt star schema (6 mart models, 46 data tests) over 99K marketplace orders, fixing customer ID and duplicate review issues that would have hidden all repeat buyers.
2. Found that late orders got 1 to 2 star reviews 62% of the time vs 9% on time, and traced lateness to 7 states with late rates up to 21%, against 4.5% in São Paulo.
3. Uncovered that multi-seller orders drew 47% bad reviews despite a 1% late rate, with half of the complaints citing missing items, and proposed a split-parcel fix.
4. Trained a time-split bad review classifier that flags the riskiest 10% of orders at dispatch with 2.5x the base rate precision (27% vs 10.6%).

Shorter versions, if space is tight:

- Analysed 99K orders with SQL and dbt; found late orders had a 62% bad review rate vs 9% on time.
- Segmented 95K customers with RFM and cohort analysis; found only 2.2% ever buy again.
